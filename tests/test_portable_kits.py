"""Verify that a single copied kit installs usable common files without its source tree."""
import shutil
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from helpers import KIT_ROOT, load_module

syncer = load_module(KIT_ROOT / "sync_kit.py", "portable_sync")


class PortableKits(unittest.TestCase):
    def test_each_standalone_kit_has_working_runner_and_instruction_targets(self):
        for name in ("codex_workflow", "claude_code_workflow", "cursor_workflow"):
            with self.subTest(kit=name), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                source = KIT_ROOT / name
                shutil.copytree(source / "common", project / ".agent-workflow")
                shutil.copy(source / "DEFINITION_OF_DONE.md", project)
                self.assertTrue((project / ".agent-workflow/WORKFLOW.md").is_file())
                self.assertTrue((project / ".agent-workflow/QUALITY.md").is_file())
                self.assertTrue((project / ".agent-workflow/INSTALL.md").is_file())
                runner = project / ".agent-workflow/scripts/run_checks.py"
                # A freshly installed but unconfigured project must fail, not pass.
                result = subprocess.run([sys.executable, str(runner)], cwd=project,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Invalid project checks", result.stderr)

                # Once configured, the relocated runner needs only its target project.
                (project / ".agent-workflow/checks.json").write_text(json.dumps({
                    "checks": [{"id": "smoke", "command": [sys.executable, "-c",
                        "from pathlib import Path; "
                        "assert Path('.agent-workflow/WORKFLOW.md').is_file(); "
                        "print('relocated project checked')"], "cwd": "."}]
                }))
                result = subprocess.run([sys.executable, str(runner)], cwd=project,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("relocated project checked", result.stdout)

    def test_check_mode_reports_drift_without_repairing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(KIT_ROOT / "shared", root / "shared")
            shutil.copytree(KIT_ROOT / "claude_code_workflow/scripts_folder",
                            root / "claude_code_workflow/scripts_folder")
            syncer.sync(root, check=False)
            target = root / "codex_workflow/AGENTS.md"
            target.write_text("local change\n")
            self.assertIn("codex_workflow/AGENTS.md", syncer.sync(root, check=True))
            self.assertEqual(target.read_text(), "local change\n")
            syncer.sync(root, check=False)
            self.assertEqual(syncer.sync(root, check=True), [])


if __name__ == "__main__":
    unittest.main()
