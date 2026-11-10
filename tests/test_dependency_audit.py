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
            Path(tmp, "package-lock.json").write_text("{}")

            def fake_run(cmd, cwd):
                return 1, "found 3 vulnerabilities"  # auditor reports findings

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
            Path(tmp, "package-lock.json").write_text("{}")
            with mock.patch("shutil.which", return_value="/usr/bin/npm"), \
                    mock.patch.object(da, "run", return_value=(0, "found 0 vulnerabilities")):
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
                        ran_any, vulns, missing, errors = da.audit(Path(tmp))
                self.assertTrue(ran_any, f"{manifest} not detected")
                self.assertFalse(vulns)
                self.assertEqual(errors, [])
                self.assertTrue(
                    any(tool_hint in m for m in missing),
                    f"expected missing-tool hint '{tool_hint}' for {manifest}: {missing}",
                )


def which_only(*tools):
    """shutil.which stand-in that finds only the named tools."""
    return lambda name: f"/usr/bin/{name}" if name in tools else None


class Recorder:
    """Fake da.run: records commands, answers from a {first-words: (code, out)} map."""

    def __init__(self, answers=None, default=(0, "")):
        self.answers = answers or {}
        self.default = default
        self.cmds = []

    def __call__(self, cmd, cwd):
        self.cmds.append(cmd)
        for key, val in self.answers.items():
            if " ".join(cmd).startswith(key):
                return val
        return self.default


class TestPythonTargetsProject(unittest.TestCase):
    """pip-audit must audit the project's dependencies, not the interpreter env."""

    def audit_cmds(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name in files:
                Path(tmp, name).write_text("x\n")
            rec = Recorder()
            with mock.patch("shutil.which", side_effect=which_only("pip-audit")), \
                    mock.patch.object(da, "run", side_effect=rec):
                code, _ = run_main(tmp)
        self.assertEqual(code, 0)
        return [c for c in rec.cmds if c[0] == "pip-audit"]

    def test_requirements_files_passed_with_r(self):
        cmds = self.audit_cmds(["requirements.txt", "requirements-dev.txt"])
        self.assertEqual(cmds, [["pip-audit", "-r", "requirements-dev.txt",
                                 "-r", "requirements.txt"]])

    def test_pyproject_audits_project_path(self):
        self.assertEqual(self.audit_cmds(["pyproject.toml"]), [["pip-audit", "."]])

    def test_never_bare_pip_audit(self):
        for files in (["requirements.txt"], ["pyproject.toml"], ["requirements-prod.txt"]):
            with self.subTest(files=files):
                for cmd in self.audit_cmds(files):
                    self.assertGreater(len(cmd), 1, "bare pip-audit audits the wrong env")


class TestNodeToolSelection(unittest.TestCase):
    def plan(self, lockfile, tools, answers=None):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "package.json").write_text("{}")
            if lockfile:
                Path(tmp, lockfile).write_text("x")
            rec = Recorder(answers)
            with mock.patch("shutil.which", side_effect=which_only(*tools)), \
                    mock.patch.object(da, "run", side_effect=rec):
                result = da.audit(Path(tmp))
        return result, rec.cmds

    def test_missing_pnpm_does_not_fall_back_to_npm(self):
        (_, _, missing, errors), cmds = self.plan("pnpm-lock.yaml", ["npm"])
        self.assertEqual(cmds, [])
        self.assertTrue(any("pnpm" in m for m in missing), missing)
        self.assertEqual(errors, [])

    def test_missing_yarn_does_not_fall_back_to_npm(self):
        (_, _, missing, _), cmds = self.plan("yarn.lock", ["npm"])
        self.assertEqual(cmds, [])
        self.assertTrue(any("yarn" in m for m in missing), missing)

    def test_yarn_v1_uses_yarn_audit(self):
        _, cmds = self.plan("yarn.lock", ["yarn"], {"yarn --version": (0, "1.22.22\n")})
        self.assertIn(["yarn", "audit"], cmds)
        self.assertNotIn(["yarn", "npm", "audit"], cmds)

    def test_yarn_berry_uses_yarn_npm_audit(self):
        _, cmds = self.plan("yarn.lock", ["yarn"], {"yarn --version": (0, "4.5.0\n")})
        self.assertIn(["yarn", "npm", "audit"], cmds)

    def test_no_lockfile_is_reported_not_run(self):
        (_, _, missing, _), cmds = self.plan(None, ["npm"])
        self.assertEqual(cmds, [])
        self.assertTrue(any("lockfile" in m for m in missing), missing)


class TestToolErrorsAreNotVulnerabilities(unittest.TestCase):
    def run_with(self, files, tools, answers, *args):
        with tempfile.TemporaryDirectory() as tmp:
            for name in files:
                Path(tmp, name).write_text("{}")
            with mock.patch("shutil.which", side_effect=which_only(*tools)), \
                    mock.patch.object(da, "run", side_effect=Recorder(answers)):
                return run_main(tmp, *args)

    def test_npm_network_error_exits_two_in_both_modes(self):
        answers = {"npm audit": (1, "npm error audit endpoint returned an error\n"
                                    "npm error code EAI_AGAIN")}
        for args in ((), ("--strict",)):
            with self.subTest(args=args):
                code, out = self.run_with(["package.json", "package-lock.json"],
                                          ["npm"], answers, *args)
                self.assertEqual(code, 2)
                self.assertIn("AUDIT ERRORS", out)
                self.assertNotIn("VULNERABILITIES REPORTED", out)

    def test_pip_audit_crash_is_error(self):
        code, out = self.run_with(["requirements.txt"], ["pip-audit"],
                                  {"pip-audit": (1, "ERROR:pip_audit._cli:Failed to install")})
        self.assertEqual(code, 2)
        self.assertIn("AUDIT ERRORS", out)

    def test_pip_audit_findings_are_vulns(self):
        code, out = self.run_with(["requirements.txt"], ["pip-audit"],
                                  {"pip-audit": (1, "Found 2 known vulnerabilities in 1 package")})
        self.assertEqual(code, 1)
        self.assertIn("VULNERABILITIES REPORTED", out)

    def test_govulncheck_exit_three_is_vulns_other_codes_error(self):
        for rc, expected in ((3, 1), (1, 2)):
            with self.subTest(rc=rc):
                code, _ = self.run_with(["go.mod"], ["govulncheck"],
                                        {"govulncheck": (rc, "")})
                self.assertEqual(code, expected)

    def test_unstartable_tool_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "requirements.txt").write_text("x\n")
            with mock.patch("shutil.which", side_effect=which_only("pip-audit")), \
                    mock.patch("subprocess.run", side_effect=FileNotFoundError("pip-audit")), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = da.main([], root=tmp)
        self.assertEqual(code, 2)

    def test_vulns_take_precedence_over_errors(self):
        answers = {"npm audit": (1, "3 vulnerabilities (1 low, 2 high)"),
                   "pip-audit": (1, "Traceback (most recent call last)")}
        code, out = self.run_with(["package.json", "package-lock.json", "requirements.txt"],
                                  ["npm", "pip-audit"], answers)
        self.assertEqual(code, 1)
        self.assertIn("AUDIT ERRORS", out)


if __name__ == "__main__":
    unittest.main()
