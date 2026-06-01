#!/usr/bin/env python3
"""Scan the current git diff for likely secrets.

Strategy:
1. If `gitleaks` is installed, run it (authoritative).
2. Always also run a lightweight regex fallback over the staged+unstaged diff,
   so the check still produces signal when gitleaks is absent.

Exit code: 0 = clean, 1 = potential secrets found, 2 = could not run.
Intended to be advisory input for /security-review and /pr pre-flight.
"""
import re
import shutil
import subprocess
import sys

PATTERNS = [
    ("AWS access key id", r"AKIA[0-9A-Z]{16}"),
    ("AWS secret access key", r"(?i)aws_secret_access_key\s*[:=]\s*['\"]?[A-Za-z0-9/+=]{40}"),
    ("Private key block", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    ("Generic API key/token", r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"]{12,}['\"]"),
    ("Slack token", r"xox[baprs]-[0-9A-Za-z-]{10,}"),
    ("Google API key", r"AIza[0-9A-Za-z_\-]{35}"),
    ("GitHub token", r"gh[pousr]_[0-9A-Za-z]{36,}"),
    ("JWT", r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
]


def run(cmd):
    return subprocess.run(cmd, text=True, capture_output=True)


def git_diff(staged=False):
    if staged:
        # only what is about to be committed — used by the pre-commit hook
        return run(["git", "diff", "--cached"]).stdout
    # staged + unstaged changes vs HEAD
    out = run(["git", "diff", "HEAD"])
    if out.returncode != 0:
        # repo with no commits yet — diff against empty tree
        out = run(["git", "diff"])
    return out.stdout


def regex_scan(diff):
    findings = []
    for lineno, line in enumerate(diff.splitlines(), 1):
        if not line.startswith("+"):  # only inspect added lines
            continue
        for name, pat in PATTERNS:
            if re.search(pat, line):
                findings.append((name, line.strip()[:120]))
    return findings


def main():
    staged = "--staged" in sys.argv[1:]
    try:
        diff = git_diff(staged=staged)
    except Exception as exc:  # noqa: BLE001
        print(f"secret_scan: could not read git diff: {exc}")
        return 2

    found = False

    if shutil.which("gitleaks"):
        print("== gitleaks ==")
        res = run(["gitleaks", "protect", "--staged", "--no-banner", "--redact"])
        print(res.stdout or res.stderr or "(no output)")
        if res.returncode != 0:
            found = True
    else:
        print("== gitleaks not installed — using regex fallback only ==")
        print("   install: https://github.com/gitleaks/gitleaks")

    print("\n== regex fallback (added lines in diff) ==")
    findings = regex_scan(diff)
    if findings:
        found = True
        for name, snippet in findings:
            print(f"  [{name}] {snippet}")
    else:
        print("  no regex matches")

    print("\nRESULT:", "POTENTIAL SECRETS FOUND" if found else "clean")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
