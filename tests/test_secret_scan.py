"""Tests for secret_scan.py: pattern detection, diff scope, exit codes.

Fake secrets are built by concatenation so this file never contains a literal
secret-shaped string (which would trip the kit's own scanners)."""
import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from helpers import CLAUDE_SCRIPTS, load_module

ss = load_module(CLAUDE_SCRIPTS / "secret_scan.py", "secret_scan")

AWS_KEY = "AKIA" + "B" * 16
SLACK_TOKEN = "xoxb-" + "1234567890-abc"
GITHUB_TOKEN = "ghp_" + "a" * 36
STRIPE_KEY = "sk_live_" + "a1B2" * 6
ANTHROPIC_KEY = "sk-ant-" + "x" * 24
GENERIC = 'api_key = "' + "supersecretvalue123" + '"'
PRIVATE_KEY = "-----BEGIN RSA PRIVATE" + " KEY-----"


def as_added_diff(*lines):
    return "\n".join("+" + l for l in lines) + "\n"


class TestRegexScan(unittest.TestCase):
    def test_detects_known_secret_shapes(self):
        cases = {
            "AWS access key id": AWS_KEY,
            "Slack token": SLACK_TOKEN,
            "GitHub token": GITHUB_TOKEN,
            "Stripe live key": STRIPE_KEY,
            "Anthropic API key": ANTHROPIC_KEY,
            "Generic API key/token": GENERIC,
            "Private key block": PRIVATE_KEY,
        }
        for name, payload in cases.items():
            with self.subTest(pattern=name):
                findings = ss.regex_scan(as_added_diff(f"x = {payload}"))
                self.assertTrue(
                    any(f[0] == name for f in findings),
                    f"{name} not detected in: {payload!r}",
                )

    def test_clean_diff_has_no_findings(self):
        diff = as_added_diff("def add(a, b):", "    return a + b")
        self.assertEqual(ss.regex_scan(diff), [])

    def test_only_added_lines_are_scanned(self):
        # the secret is on a removed line — must not be flagged
        diff = "-x = " + AWS_KEY + "\n context line\n"
        self.assertEqual(ss.regex_scan(diff), [])

    def test_file_header_is_not_scanned(self):
        diff = "+++ b/" + AWS_KEY + "\n"
        self.assertEqual(ss.regex_scan(diff), [])


class TestMainInGitRepo(unittest.TestCase):
    """Integration: real git repo, staged scope, exit codes. gitleaks is
    disabled via mock so results are deterministic on any machine."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.prev_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        for cmd in (
            ["git", "init", "-q"],
            ["git", "config", "user.email", "t@t.t"],
            ["git", "config", "user.name", "t"],
        ):
            subprocess.run(cmd, check=True, capture_output=True)
        with open("base.txt", "w") as f:
            f.write("hello\n")
        subprocess.run(["git", "add", "."], check=True, capture_output=True)
        subprocess.run(["git", "commit", "-q", "-m", "init"], check=True,
                       capture_output=True)

    def tearDown(self):
        os.chdir(self.prev_cwd)
        self.tmp.cleanup()

    def run_main(self, *args):
        with mock.patch("shutil.which", return_value=None), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            code = ss.main(list(args))
        return code, out.getvalue()

    def test_staged_secret_blocks(self):
        with open("config.py", "w") as f:
            f.write("aws = '" + AWS_KEY + "'\n")
        subprocess.run(["git", "add", "config.py"], check=True, capture_output=True)
        code, out = self.run_main("--staged")
        self.assertEqual(code, 1)
        self.assertIn("POTENTIAL SECRETS FOUND", out)

    def test_clean_staged_passes(self):
        with open("clean.py", "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "add", "clean.py"], check=True, capture_output=True)
        code, out = self.run_main("--staged")
        self.assertEqual(code, 0)
        self.assertIn("clean", out)

    def test_unstaged_secret_found_without_staged_flag(self):
        # unstaged change must be visible in default mode but NOT in --staged
        with open("base.txt", "a") as f:
            f.write("token = '" + GITHUB_TOKEN + "'\n")
        code_default, _ = self.run_main()
        code_staged, _ = self.run_main("--staged")
        self.assertEqual(code_default, 1)
        self.assertEqual(code_staged, 0)


class TestGitleaksIntegrationContract(unittest.TestCase):
    def test_gitleaks_receives_same_diff(self):
        """gitleaks_scan must be fed the exact diff text (scope consistency)."""
        captured = {}

        def fake_run(cmd, **kwargs):
            captured["cmd"] = cmd
            captured["input"] = kwargs.get("input")
            return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

        diff = as_added_diff("x = 1")
        with mock.patch("shutil.which", return_value="/usr/bin/gitleaks"), \
                mock.patch.object(ss, "run", side_effect=fake_run), \
                contextlib.redirect_stdout(io.StringIO()):
            result = ss.gitleaks_scan(diff)
        self.assertIs(result, False)
        self.assertEqual(captured["input"], diff)
        self.assertIn("stdin", captured["cmd"])


if __name__ == "__main__":
    unittest.main()
