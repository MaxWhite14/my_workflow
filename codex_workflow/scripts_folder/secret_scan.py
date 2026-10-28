#!/usr/bin/env python3
"""Scan a git diff for likely secrets.

Scope (identical for every engine — no mixed-scope results):
  default   : staged + unstaged changes vs HEAD
  --staged  : only what is about to be committed (used by the pre-commit hook)

Strategy:
1. Compute the diff once.
2. If `gitleaks` is installed, feed that same diff to it via stdin
   (supports both the new `gitleaks stdin` and the legacy `detect --pipe` CLI).
3. Always also run a lightweight regex fallback over the same diff,
   so the check still produces signal when gitleaks is absent.

Exit code: 0 = clean, 1 = potential secrets found, 2 = could not run.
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
    ("Stripe live key", r"sk_live_[0-9a-zA-Z]{24,}"),
    ("Anthropic API key", r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("JWT", r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
]


def run(cmd, **kwargs):
    return subprocess.run(cmd, text=True, capture_output=True, **kwargs)


def git_diff(staged=False):
    if staged:
        return run(["git", "diff", "--cached"]).stdout
    out = run(["git", "diff", "HEAD"])
    if out.returncode != 0:
        # repo with no commits yet — fall back to plain worktree diff
        out = run(["git", "diff"])
    return out.stdout


def gitleaks_scan(diff):
    """Run gitleaks over the given diff text. Returns True if leaks found,
    None if gitleaks could not be used."""
    if not shutil.which("gitleaks"):
        return None
    # gitleaks >= 8.19: `gitleaks stdin`; older: `gitleaks detect --pipe`
    for cmd in (["gitleaks", "stdin", "--no-banner", "--redact"],
                ["gitleaks", "detect", "--pipe", "--no-banner", "--redact"]):
        res = run(cmd, input=diff)
        combined = (res.stdout or "") + (res.stderr or "")
        if res.returncode == 0:
            print(combined or "(no output)")
            return False
        if res.returncode == 1 and "unknown command" not in combined.lower() \
                and "unknown flag" not in combined.lower():
            print(combined or "(no output)")
            return True
        # CLI shape not supported by this gitleaks version — try the next one
    print("gitleaks present but no supported CLI mode worked — regex fallback only")
    return None


def regex_scan(diff):
    findings = []
    for line in diff.splitlines():
        # only inspect added lines, skip the +++ file header
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for name, pat in PATTERNS:
            if re.search(pat, line):
                findings.append((name, line.strip()[:120]))
    return findings


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    staged = "--staged" in argv
    try:
        diff = git_diff(staged=staged)
    except Exception as exc:  # noqa: BLE001
        print(f"secret_scan: could not read git diff: {exc}")
        return 2

    scope = "staged changes" if staged else "staged + unstaged changes vs HEAD"
    print(f"scope: {scope}")

    found = False

    print("\n== gitleaks ==")
    leaks = gitleaks_scan(diff)
    if leaks is None:
        if not shutil.which("gitleaks"):
            print("gitleaks not installed — regex fallback only")
            print("install: https://github.com/gitleaks/gitleaks")
    elif leaks:
        found = True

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
