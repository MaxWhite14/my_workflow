"""Tests for the Claude Code PreToolUse hook (precommit_guard.py):
command matching, --no-verify blocking, secret-scan gating, exit codes."""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import CLAUDE_SETTINGS, load_module

pg = load_module(CLAUDE_SETTINGS / "precommit_guard.py", "precommit_guard")


def run_guard(payload):
    stdin = io.StringIO(json.dumps(payload))
    stderr = io.StringIO()
    with mock.patch.object(sys, "stdin", stdin), \
            contextlib.redirect_stderr(stderr):
        code = pg.main()
    return code, stderr.getvalue()


def bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


class TestCommandMatching(unittest.TestCase):
    def test_matches_plain_and_compound_git_commit(self):
        for cmd in ("git commit -m 'x'",
                    "cd src && git commit -m 'x'",
                    "git -C /repo commit --amend"):
            with self.subTest(cmd=cmd):
                self.assertTrue(pg.is_git_commit(cmd))

    def test_ignores_non_commit_commands(self):
        for cmd in ("git status", "git diff", "echo commit", "npm test",
                    "git log --oneline"):
            with self.subTest(cmd=cmd):
                self.assertFalse(pg.is_git_commit(cmd))


class TestGuardDecisions(unittest.TestCase):
    def test_non_bash_tool_allowed(self):
        code, _ = run_guard({"tool_name": "Read", "tool_input": {}})
        self.assertEqual(code, 0)

    def test_non_commit_bash_allowed(self):
        code, _ = run_guard(bash("git status"))
        self.assertEqual(code, 0)

    def test_no_verify_is_blocked(self):
        code, err = run_guard(bash("git commit --no-verify -m 'x'"))
        self.assertEqual(code, 2)
        self.assertIn("no-verify", err)

    def test_malformed_input_does_not_block(self):
        stdin = io.StringIO("not json")
        with mock.patch.object(sys, "stdin", stdin):
            self.assertEqual(pg.main(), 0)


class TestSecretGating(unittest.TestCase):
    def _fake_scan(self, exit_code):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False)
        tmp.write(f"import sys\nprint('scan output')\nsys.exit({exit_code})\n")
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        return Path(tmp.name)

    def test_commit_blocked_when_scan_finds_secrets(self):
        scan = self._fake_scan(1)
        with mock.patch.object(pg, "find_secret_scan", return_value=scan):
            code, err = run_guard(bash("git commit -m 'add config'"))
        self.assertEqual(code, 2)
        self.assertIn("BLOCKED", err)

    def test_commit_allowed_when_scan_clean(self):
        scan = self._fake_scan(0)
        with mock.patch.object(pg, "find_secret_scan", return_value=scan):
            code, _ = run_guard(bash("git commit -m 'add config'"))
        self.assertEqual(code, 0)

    def test_commit_allowed_when_scan_missing(self):
        with mock.patch.object(pg, "find_secret_scan", return_value=None):
            code, _ = run_guard(bash("git commit -m 'x'"))
        self.assertEqual(code, 0)


class TestSettingsTemplate(unittest.TestCase):
    def test_settings_json_wires_the_guard(self):
        settings = json.loads(
            (CLAUDE_SETTINGS / "settings.json").read_text(encoding="utf-8")
        )
        hooks = settings["hooks"]["PreToolUse"]
        bash_hooks = [h for h in hooks if h.get("matcher") == "Bash"]
        self.assertTrue(bash_hooks, "no PreToolUse matcher for Bash")
        commands = [h["command"] for entry in bash_hooks for h in entry["hooks"]]
        self.assertTrue(any("precommit_guard.py" in c for c in commands))
        # permission sanity: commits must not be silently allowed
        ask = " ".join(settings["permissions"]["ask"])
        deny = " ".join(settings["permissions"]["deny"])
        self.assertIn("git commit", ask)
        self.assertIn("git push --force", deny)


if __name__ == "__main__":
    unittest.main()
