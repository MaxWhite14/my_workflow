"""kit/install.py: idempotent install, conflict detection and dry run.

Each test installs into a temporary directory and asserts on the files and the
manifest, not on the installer's internal state.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
INSTALL = KIT_ROOT / "kit" / "install.py"


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name)

    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(INSTALL), "--target", str(self.target), *args],
            capture_output=True, text=True, timeout=120)

    def manifest(self):
        return json.loads((self.target / ".agent-workflow/kit.json").read_text())

    def test_clean_install_writes_the_adapter_and_a_manifest(self):
        result = self.run_install("--adapter", "codex", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertGreater(len(report["created"]), 50)
        self.assertEqual(report["conflicts"], [])
        self.assertEqual(self.manifest()["adapter"], "codex")
        for relative in ("AGENTS.md", "DEFINITION_OF_DONE.md",
                         ".agent-workflow/WORKFLOW.md", ".agent-workflow/QUALITY.md"):
            self.assertTrue((self.target / relative).is_file(), relative)
        # The count follows the kit: a hardcoded number goes stale the moment a
        # skill is added.
        expected = len([p for p in (KIT_ROOT / "shared" / "skills_folder").iterdir() if p.is_dir()])
        self.assertEqual(len(list((self.target / ".agents/skills").iterdir())), expected)
        self.assertTrue((self.target / ".codex/scripts/secret_scan.py").is_file())

    def test_second_run_of_the_same_version_changes_nothing(self):
        self.run_install("--adapter", "codex")
        before = {p: p.stat().st_mtime_ns for p in self.target.rglob("*") if p.is_file()}
        result = self.run_install("--adapter", "codex", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["created"], [])
        self.assertEqual(report["updated"], [])
        self.assertGreater(report["unchanged"], 50)
        after = {p: p.stat().st_mtime_ns for p in self.target.rglob("*") if p.is_file()}
        # The manifest is the only file a no-op run may rewrite.
        changed = {p for p in before if before[p] != after.get(p)}
        self.assertTrue(changed <= {self.target / ".agent-workflow/kit.json"}, changed)

    def test_a_user_edit_is_a_conflict_and_is_never_overwritten(self):
        self.run_install("--adapter", "codex")
        edited = self.target / "AGENTS.md"
        edited.write_text(edited.read_text() + "\n## This repository\n\nmine\n")
        kept = edited.read_bytes()
        for _ in range(3):  # the conflict must stay a conflict on every later run
            result = self.run_install("--adapter", "codex", "--json")
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["conflicts"], ["AGENTS.md"])
            self.assertEqual(edited.read_bytes(), kept)
        # Everything else is still installed.
        self.assertTrue((self.target / ".agent-workflow/WORKFLOW.md").is_file())

    def test_a_file_the_kit_never_installed_is_left_alone(self):
        own = self.target / "DEFINITION_OF_DONE.md"
        own.write_text("project rules\n")
        result = self.run_install("--adapter", "codex", "--json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("DEFINITION_OF_DONE.md", json.loads(result.stdout)["conflicts"])
        self.assertEqual(own.read_text(), "project rules\n")

    def test_dry_run_writes_nothing(self):
        result = self.run_install("--adapter", "codex", "--dry-run", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.target.iterdir()), [])
        report = json.loads(result.stdout)
        self.assertGreater(len(report["created"]), 50)
        self.assertTrue(report["dry_run"])

    def test_project_owned_files_are_never_written(self):
        (self.target / ".agent-workflow").mkdir(parents=True)
        (self.target / ".agent-workflow/checks.json").write_text('{"checks": []}\n')
        self.run_install("--adapter", "codex")
        self.assertEqual((self.target / ".agent-workflow/checks.json").read_text(),
                         '{"checks": []}\n')

    def test_every_adapter_installs_its_own_entry_file(self):
        expected = {"codex": "AGENTS.md", "claude": "CLAUDE.md",
                    "cursor": ".cursor/rules/00-global.mdc", "zcode": "AGENTS.md"}
        for adapter, entry in expected.items():
            with self.subTest(adapter=adapter), tempfile.TemporaryDirectory() as tmp:
                result = subprocess.run(
                    [sys.executable, "-B", str(INSTALL), "--target", tmp,
                     "--adapter", adapter], capture_output=True, text=True, timeout=120)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((Path(tmp) / entry).is_file(), entry)

    def test_an_unknown_adapter_is_refused(self):
        result = self.run_install("--adapter", "not-an-adapter")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)

    def test_a_missing_target_is_refused(self):
        result = subprocess.run(
            [sys.executable, "-B", str(INSTALL), "--target", "/nonexistent-path-for-test",
             "--adapter", "codex"], capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
