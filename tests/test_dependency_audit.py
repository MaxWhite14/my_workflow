"""Tests for dependency_audit.py: stack detection, advisory vs strict modes,
exit codes."""
import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import CLAUDE_SCRIPTS, load_module

da = load_module(CLAUDE_SCRIPTS / "dependency_audit.py", "dependency_audit")


def run_main(root, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = da.main(list(args), root=root)
    return code, out.getvalue()


class TestNoManifest(unittest.TestCase):
    def test_empty_dir_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = run_main(tmp)
        self.assertEqual(code, 0)
        self.assertIn("No supported manifest", out)


class TestMissingTools(unittest.TestCase):
    """Python project detected but pip-audit absent."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        Path(self.tmp.name, "requirements.txt").write_text("requests\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_mode_is_advisory_exit_zero(self):
        with mock.patch("shutil.which", return_value=None):
            code, out = run_main(self.tmp.name)
        self.assertEqual(code, 0)
        self.assertIn("MISSING AUDIT TOOLS", out)
        self.assertIn("advisory", out)

    def test_strict_mode_fails_on_missing_tools(self):
        with mock.patch("shutil.which", return_value=None):
            code, out = run_main(self.tmp.name, "--strict")
        self.assertEqual(code, 2)
        self.assertIn("strict", out)


class TestVulnerabilitiesFound(unittest.TestCase):
    def test_vulns_exit_one_in_both_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "package.json").write_text("{}")

            def fake_run(cmd, cwd):
                return 1  # auditor reports vulnerabilities

            with mock.patch("shutil.which", return_value="/usr/bin/npm"), \
                    mock.patch.object(da, "run", side_effect=fake_run):
                code_default, out = run_main(tmp)
                code_strict, _ = run_main(tmp, "--strict")
        self.assertEqual(code_default, 1)
        self.assertEqual(code_strict, 1)
        self.assertIn("VULNERABILITIES REPORTED", out)


class TestCleanAudit(unittest.TestCase):
    def test_clean_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "package.json").write_text("{}")
            with mock.patch("shutil.which", return_value="/usr/bin/npm"), \
                    mock.patch.object(da, "run", return_value=0):
                code, out = run_main(tmp)
        self.assertEqual(code, 0)
        self.assertIn("RESULT: clean", out)


class TestStackDetection(unittest.TestCase):
    def test_detects_each_supported_stack(self):
        manifests = {
            "package.json": "npm/pnpm/yarn",
            "requirements.txt": "pip-audit",
            "pyproject.toml": "pip-audit",
            "Cargo.toml": "cargo-audit",
            "go.mod": "govulncheck",
        }
        for manifest, tool_hint in manifests.items():
            with self.subTest(manifest=manifest):
                with tempfile.TemporaryDirectory() as tmp:
                    Path(tmp, manifest).write_text("x")
                    with mock.patch("shutil.which", return_value=None):
                        ran_any, vulns, missing = da.audit(Path(tmp))
                self.assertTrue(ran_any, f"{manifest} not detected")
                self.assertFalse(vulns)
                self.assertTrue(
                    any(tool_hint in m for m in missing),
                    f"expected missing-tool hint '{tool_hint}' for {manifest}: {missing}",
                )


if __name__ == "__main__":
    unittest.main()
