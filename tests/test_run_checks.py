"""Real subprocess checks in disposable projects; no application tools required."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from helpers import KIT_ROOT, load_module

runner = load_module(KIT_ROOT / "shared/scripts/run_checks.py", "project_checks")


class ProjectChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.config = self.root / ".agent-workflow/checks.json"
        self.config.parent.mkdir()

    def configure(self, checks):
        self.config.write_text(json.dumps({"checks": checks}))

    def check(self, ident="unit", code="raise SystemExit(0)", **extra):
        return dict(id=ident, command=[sys.executable, "-c", code], **extra)

    def run_checks(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return runner.main(["--root", str(self.root), *args])

    def test_missing_and_empty_config_fail(self):
        self.assertEqual(self.run_checks(), 2)
        self.configure([])
        self.assertEqual(self.run_checks(), 2)

    def test_malformed_config_fails(self):
        self.config.write_text("not json")
        self.assertEqual(self.run_checks(), 2)

    def test_pass_and_failure_propagate(self):
        self.configure([self.check()])
        self.assertEqual(self.run_checks(), 0)
        self.configure([self.check(code="raise SystemExit(7)")])
        self.assertEqual(self.run_checks(), 1)

    def test_missing_tool_fails(self):
        self.configure([dict(id="missing", command=[str(self.root / "absent-tool")])])
        self.assertEqual(self.run_checks(), 1)

    def test_selection_does_not_run_other_checks(self):
        self.configure([self.check(), self.check("fail", "raise SystemExit(9)")])
        self.assertEqual(self.run_checks("--check", "unit"), 0)
        self.assertEqual(self.run_checks(), 1)

    def test_unknown_selection_fails_before_execution(self):
        self.configure([self.check(code="from pathlib import Path; Path('ran').touch()")])
        self.assertEqual(self.run_checks("--check", "typo"), 2)
        self.assertFalse((self.root / "ran").exists())

    def test_duplicate_ids_and_shell_strings_rejected(self):
        self.configure([self.check(), self.check()])
        self.assertEqual(self.run_checks(), 2)
        self.configure([dict(id="unit", command="echo passed")])
        self.assertEqual(self.run_checks(), 2)

    def test_cwd_is_respected(self):
        (self.root / "package").mkdir()
        self.configure([self.check(cwd="package", code="from pathlib import Path; assert Path.cwd().name == 'package'")])
        self.assertEqual(self.run_checks(), 0)

    def test_parent_and_symlink_escape_rejected(self):
        self.configure([self.check(cwd="..")])
        self.assertEqual(self.run_checks(), 2)
        (self.root / "escape").symlink_to(self.root.parent, target_is_directory=True)
        self.configure([self.check(cwd="escape")])
        self.assertEqual(self.run_checks(), 2)

    def test_timeout_fails_hanging_check(self):
        self.configure([self.check(code="import time; time.sleep(30)", timeout=0.5),
                        self.check("after")])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runner.main(["--root", str(self.root)]), 1)
        self.assertIn("unit: Failed (timeout after 0.5s)", out.getvalue())
        self.assertIn("after: Passed", out.getvalue())

    def test_timeout_within_limit_passes(self):
        self.configure([self.check(timeout=60)])
        self.assertEqual(self.run_checks(), 0)

    def test_invalid_timeout_rejected(self):
        for bad in (0, -1, "10", True, None, float("inf"), [5]):
            with self.subTest(timeout=bad):
                check = self.check(code="from pathlib import Path; Path('ran').touch()", timeout=bad)
                self.config.write_text(json.dumps({"checks": [check]}, allow_nan=True))
                self.assertEqual(self.run_checks(), 2)
                self.assertFalse((self.root / "ran").exists())

    def test_no_implicit_success_cache(self):
        self.configure([self.check(code="from pathlib import Path; p=Path('count'); p.write_text(str(int(p.read_text())+1) if p.exists() else '1')")])
        self.assertEqual(self.run_checks(), 0)
        self.assertEqual(self.run_checks(), 0)
        self.assertEqual((self.root / "count").read_text(), "2")


if __name__ == "__main__":
    unittest.main()
