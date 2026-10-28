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
