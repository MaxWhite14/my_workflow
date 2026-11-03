"""Tests for validate_kit.py: passes on the real kit, and actually catches
the failure classes it claims to (stub skills, content drift, parity breaks)."""
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import KIT_ROOT, load_module

vk = load_module(KIT_ROOT / "validate_kit.py", "validate_kit")


def run_validator():
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = vk.main()
    return code, out.getvalue()


class TestRealKitIsConsistent(unittest.TestCase):
    def test_validator_passes_on_the_kit(self):
        code, out = run_validator()
        self.assertEqual(code, 0, f"validator failed on the real kit:\n{out}")
        self.assertIn("OK: kit is consistent", out)


class MutatedKit(unittest.TestCase):
    """Copy the kit to a temp dir, point the validator at it, break things."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name in ("claude_code_workflow", "cursor_workflow", "codex_workflow", "shared"):
            shutil.copytree(KIT_ROOT / name, self.root / name,
                            ignore=shutil.ignore_patterns(".DS_Store"))
        for name in ("VERSION", "CHANGELOG.md", "LICENSE", "README.md", "INSTALL.md", "sync_kit.py", "SCENARIOS.md"):
            shutil.copy(KIT_ROOT / name, self.root / name)
        # repoint module globals at the copy
        self._saved = (vk.ROOT, vk.SETS)
        vk.ROOT = self.root
        vk.SETS = {
            "claude": self.root / "claude_code_workflow",
            "cursor": self.root / "cursor_workflow",
            "codex": self.root / "codex_workflow",
        }

    def tearDown(self):
        vk.ROOT, vk.SETS = self._saved
        self.tmp.cleanup()

    def test_clean_copy_passes(self):
        code, _ = run_validator()
        self.assertEqual(code, 0)

    def test_detects_stub_skill(self):
        sk = vk.SETS["claude"] / "skills_folder" / "debug" / "SKILL.md"
        sk.write_text("---\ndescription: \"x\"\n---\n\n# /debug\n\nshort.\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("stub", out)

    def test_detects_script_content_drift(self):
        target = vk.SETS["cursor"] / "scripts_folder" / "secret_scan.py"
        target.write_text(target.read_text() + "\n# drifted\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("drift", out)

    def test_detects_skill_parity_break(self):
        shutil.rmtree(vk.SETS["cursor"] / "skills_folder" / "loop")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("missing in cursor", out)

    def test_detects_codex_drift(self):
        target = vk.SETS["codex"] / "AGENTS.md"
        target.write_text(target.read_text() + "\nUnexpected rule\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("drift", out)

    def test_accepts_short_complete_skill(self):
        sk = self.root / "shared/skills_folder/example"
        sk.mkdir()
        (sk / "SKILL.md").write_text('---\nname: example\ndescription: "Example procedure"\n---\n\n## Procedure\nDo the requested operation and verify its result.\n')
        self.assertIn("example", vk.skill_names(self.root / "shared"))
        self.assertFalse(vk.errors)

    def test_detects_missing_swarm_policy(self):
        (self.root / "shared/SWARM.md").unlink()
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("shared/SWARM.md", out)

    def test_detects_agreement_without_swarm_reference(self):
        source = self.root / "shared/WORKFLOW.md"
        source.write_text(source.read_text().replace("SWARM.md", "WORKFLOW.md"))
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("swarm policy", out)

    def test_detects_missing_detail_file(self):
        (self.root / "shared/MEMORY.md").unlink()
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("shared/MEMORY.md", out)

    def test_detects_agreement_without_detail_pointer(self):
        source = self.root / "shared/WORKFLOW.md"
        source.write_text(source.read_text().replace("`.agent-workflow/VERIFICATION.md`", "the details"))
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("does not point to its details (VERIFICATION.md)", out)

    def test_detects_broken_reference(self):
        source = self.root / "shared/WORKFLOW.md"
        source.write_text(source.read_text() + "\n[required](missing.md)\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("broken local reference", out)

    def test_detects_missing_settings_template(self):
        (vk.SETS["claude"] / "settings_folder" / "settings.json").unlink()
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("settings.json", out)

    def test_detects_readme_drift_twin(self):
        (self.root / "README_FINAL.md").write_text("# twin\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("README_FINAL", out)

    def test_detects_removed_mechanism_reference(self):
        readme = vk.SETS["claude"] / "readme.md"
        readme.write_text(readme.read_text() + "\nsee commands_folder for more\n")
        code, out = run_validator()
        self.assertEqual(code, 1)
        self.assertIn("commands_folder", out)


if __name__ == "__main__":
    unittest.main()
