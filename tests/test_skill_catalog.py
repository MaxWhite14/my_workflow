"""Discovery must stay read-only, bounded and conservative about invocation policy."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from helpers import KIT_ROOT, load_module

catalog = load_module(KIT_ROOT / "shared/scripts/skill_catalog.py", "skill_catalog")


class Catalog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()

    def skill(self, relative="skills/example", name="example", description='"Test a backend"', extra="", sidecar=None):
        folder = self.root / relative
        folder.mkdir(parents=True)
        path = folder / "SKILL.md"
        path.write_text(f"---\nname: {name}\ndescription: {description}\n{extra}---\n\nPRIVATE BODY MUST NOT BE INDEXED\n")
        if sidecar is not None:
            (folder / "agents").mkdir()
            (folder / "agents/openai.yaml").write_text(sidecar)
        return path

    def test_metadata_only(self):
        path = self.skill()
        before = path.read_bytes()
        records = catalog.discover([path.parent.parent])
        self.assertEqual(records[0]["name"], "example")
        self.assertNotIn("PRIVATE BODY", json.dumps(records))
        self.assertEqual(path.read_bytes(), before)

    def test_multiline_description(self):
        path = self.skill(description=">-\n  Evaluate extraction\n  and tool selection")
        self.assertEqual(catalog.inspect_skill(path)["description"], "Evaluate extraction and tool selection")

    def test_explicit_only_claude(self):
        path = self.skill(extra="disable-model-invocation: true\n")
        self.assertEqual(catalog.inspect_skill(path)["selection"], "explicit-only")

    def test_explicit_only_codex(self):
        path = self.skill(sidecar="policy:\n  allow_implicit_invocation: false\n")
        self.assertEqual(catalog.inspect_skill(path)["selection"], "explicit-only")

    def test_enabled_codex_block_policy_is_candidate(self):
        path = self.skill(sidecar="policy:\n  allow_implicit_invocation: true\n")
        self.assertEqual(catalog.inspect_skill(path)["selection"], "candidate")

    def test_unknown_policy_requires_review(self):
        path = self.skill(sidecar="policy: {allow_implicit_invocation: false}\n")
        self.assertEqual(catalog.inspect_skill(path)["selection"], "review-required")

    def test_unknown_boolean_requires_review(self):
        path = self.skill(extra="disable-model-invocation: yes\n")
        self.assertEqual(catalog.inspect_skill(path)["selection"], "review-required")

    def test_quoted_policy_key_is_not_implicitly_enabled(self):
        path = self.skill(extra='"disable-model-invocation": true\n')
        self.assertEqual(catalog.inspect_skill(path)["selection"], "review-required")

    def test_duplicate_names_preserve_paths(self):
        self.skill("personal/example")
        self.skill("project/example")
        records = catalog.discover([self.root / "personal", self.root / "project"])
        self.assertEqual(len(records), 2)
        self.assertNotEqual(records[0]["path"], records[1]["path"])

    def test_symlink_aliases_and_cycles_do_not_duplicate_or_hang(self):
        path = self.skill()
        (path.parent.parent / "alias").symlink_to(path.parent, target_is_directory=True)
        (path.parent.parent / "cycle").symlink_to(path.parent.parent, target_is_directory=True)
        records = catalog.discover([path.parent.parent, path])
        self.assertEqual(len(records), 1)

    def test_oversized_skill_file_rejected_before_reading(self):
        path = self.skill()
        with path.open("a") as stream:
            stream.write("x" * 4096)
        with patch.object(catalog, "MAX_FILE", 1024):
            record = catalog.inspect_skill(path)
        self.assertIn("too large", record["issue"])
        self.assertEqual(record["selection"], "review-required")

    def test_single_huge_line_is_read_bounded(self):
        folder = self.root / "skills/huge"
        folder.mkdir(parents=True)
        path = folder / "SKILL.md"
        path.write_text("-" * (catalog.MAX_HEADER * 4))
        reads = []
        real_open = Path.open

        def spy_open(self_path, *args, **kwargs):
            stream = real_open(self_path, *args, **kwargs)
            original = stream.readline
            stream.readline = lambda size=-1: reads.append(size) or original(size)
            return stream

        with patch.object(catalog.Path, "open", spy_open):
            record = catalog.inspect_skill(path)
        self.assertEqual(record["issue"], "missing frontmatter")
        self.assertTrue(reads and all(0 < size <= catalog.MAX_HEADER + 1 for size in reads))

    def test_huge_frontmatter_line_rejected(self):
        path = self.skill(extra="note: " + "y" * (catalog.MAX_HEADER * 2) + "\n")
        self.assertEqual(catalog.inspect_skill(path)["issue"], "frontmatter too large")

    def test_sidecar_must_be_small_regular_file(self):
        path = self.skill()
        (path.parent / "agents").mkdir()
        (path.parent / "agents/openai.yaml").symlink_to("/dev/zero")
        record = catalog.inspect_skill(path)
        self.assertIn("not a regular file", record["issue"])
        self.assertEqual(record["selection"], "review-required")
        (path.parent / "agents/openai.yaml").unlink()
        (path.parent / "agents/openai.yaml").write_text("policy:\n" + "#" * 4096 + "\n")
        with patch.object(catalog, "MAX_FILE", 1024):
            self.assertIn("too large", catalog.inspect_skill(path)["issue"])

    def test_nested_symlink_outside_root_is_skipped(self):
        outside = self.skill("outside/leaked")
        inside = self.skill("skills/group/kept")
        (inside.parent.parent / "escape").symlink_to(outside.parent, target_is_directory=True)
        records = catalog.discover([self.root / "skills"])
        self.assertEqual([r["path"] for r in records], [str(inside)])

    def test_top_level_symlinked_skill_is_listed(self):
        # The skills CLI installs a skill as a link from the skills dir to a canonical copy.
        canonical = self.skill("canonical/linked", name="linked", description='"Linked skill"')
        (self.root / "skills").mkdir()
        (self.root / "skills/linked").symlink_to(canonical.parent, target_is_directory=True)
        records = catalog.discover([self.root / "skills"])
        self.assertEqual([r["name"] for r in records], ["linked"])

    def test_root_reached_through_symlink_is_deduped(self):
        path = self.skill()
        alias = self.root / "alias-skills"
        alias.symlink_to(path.parent.parent, target_is_directory=True)
        records = catalog.discover([path.parent.parent, alias, path.parent.parent])
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["path"], str(path))

    def test_system_skills_left_to_host(self):
        self.skill("skills/.system/internal")
        self.skill("skills/personal")
        self.assertEqual(len(catalog.discover([self.root / "skills"])), 1)

    def test_malformed_metadata_stays_visible_but_not_eligible(self):
        path = self.skill(description="[complex, yaml]")
        record = catalog.inspect_skill(path)
        self.assertEqual(record["selection"], "review-required")
        self.assertIn("issue", record)

    def test_discovery_respects_project_boundary_and_custom_codex_home(self):
        project = self.root / "repo"
        (project / ".git").mkdir(parents=True)
        child = project / "service"
        child.mkdir()
        home = self.root / "home"
        custom = self.root / "custom-codex"
        roots = catalog.roots_for(child, home, custom)
        self.assertIn(project / ".agents/skills", roots)
        self.assertIn(child / ".agents/skills", roots)
        self.assertIn(custom / "skills", roots)
        self.assertNotIn(self.root / ".agents/skills", roots)

    def test_zcode_roots_of_project_and_home_are_scanned(self):
        project = self.root / "repo"
        project.mkdir()
        home = self.root / "home"
        roots = catalog.roots_for(project, home, self.root / "codex")
        self.assertIn(project / ".zcode/skills", roots)
        self.assertIn(home / ".zcode/skills", roots)

    def test_cli_query_does_not_search_bodies(self):
        self.skill("home/.claude/skills/example", description='"Проверка backend"')
        with patch.object(catalog.Path, "home", return_value=self.root / "home"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(catalog.main(["--project-root", str(self.root), "--query", "BACKEND"]), 0)
            self.assertEqual(json.loads(out.getvalue())["name"], "example")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                catalog.main(["--project-root", str(self.root), "--query", "PRIVATE BODY"])
            self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
