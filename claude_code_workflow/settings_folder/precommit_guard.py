#!/usr/bin/env python3
"""Claude Code PreToolUse hook: deterministic secret gate for `git commit`.

Wired in settings.json (hooks.PreToolUse, matcher "Bash"). When the agent is
about to run a Bash command containing `git commit`, this hook runs
secret_scan.py --staged first. The prompt-level gates rely on the model
following instructions; this hook does not.

Exit codes (Claude Code hook contract):
  0 = allow the tool call;
  2 = block the tool call; stderr is fed back to the model.

`git commit --no-verify` from the agent is also blocked: bypassing the scan
is a human decision — the user can run it in their own terminal.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def find_secret_scan():
    candidates = []
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    if project_dir:
        root = Path(project_dir)
        candidates += [
            root / ".claude" / "scripts" / "secret_scan.py",
            root / "scripts" / "secret_scan.py",
        ]
    # installed layout: .claude/hooks/precommit_guard.py -> .claude/scripts/
    here = Path(__file__).resolve()
    candidates.append(here.parent.parent / "scripts" / "secret_scan.py")
    for c in candidates:
        if c.exists():
            return c
    return None


def is_git_commit(command):
    # match `git commit` also inside compound commands (cd x && git commit ...)
    return bool(re.search(r"\bgit(\s+\S+)*?\s+commit\b", command))


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:  # noqa: BLE001 — malformed hook input must not block work
        return 0

    if payload.get("tool_name") != "Bash":
        return 0
    command = (payload.get("tool_input") or {}).get("command", "")
    if not is_git_commit(command):
        return 0

    if "--no-verify" in command or re.search(r"\s-n\b", command):
        sys.stderr.write(
            "BLOCKED: do not bypass the pre-commit secret scan with --no-verify.\n"
            "If the finding is a false positive, report it and let the user "
            "commit manually from their terminal.\n"
        )
        return 2

    scan = find_secret_scan()
    if scan is None:
        # nothing to enforce with — allow rather than break commits
        return 0

    res = subprocess.run(
        [sys.executable, str(scan), "--staged"], text=True, capture_output=True
    )
    if res.returncode == 1:
        sys.stderr.write(
            "BLOCKED: potential secrets in staged changes — commit refused.\n\n"
            + (res.stdout or "")
            + "\nRemove the secrets (or unstage the offending lines) and retry.\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
