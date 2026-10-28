#!/usr/bin/env python3
"""Run dependency vulnerability audit for the detected stack.

Detects the package manager from lockfiles/manifests and runs the matching
audit command if the tool is available.

Modes:
  default   : advisory — missing audit tools are reported but do NOT fail
              the run (exit 0), so the check is safe to require in CI even
              on machines without every auditor installed.
  --strict  : missing tools for a detected stack are treated as a failure
              (exit 2) — use once your CI installs the auditors.

Exit code: 0 = clean / nothing to audit / tools missing (default mode),
1 = vulnerabilities reported, 2 = tools missing (--strict only).
"""
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd):
    print(f"$ {' '.join(cmd)}")
    res = subprocess.run(cmd, text=True, capture_output=True, cwd=cwd)
    print(res.stdout or res.stderr or "(no output)")
    return res.returncode


def audit(root):
    """Returns (ran_any, vulns_found, missing_tools)."""
    ran_any = False
    vulns = False
    missing = []

    # --- Node ---
    if (root / "package.json").exists():
        ran_any = True
        if (root / "pnpm-lock.yaml").exists() and shutil.which("pnpm"):
            vulns |= run(["pnpm", "audit"], root) != 0
        elif (root / "yarn.lock").exists() and shutil.which("yarn"):
            vulns |= run(["yarn", "npm", "audit"], root) != 0
        elif shutil.which("npm"):
            vulns |= run(["npm", "audit"], root) != 0
        else:
            missing.append("npm/pnpm/yarn (Node project detected)")

    # --- Python ---
    if (root / "pyproject.toml").exists() or (root / "requirements.txt").exists():
        ran_any = True
        if shutil.which("pip-audit"):
            vulns |= run(["pip-audit"], root) != 0
        else:
            missing.append("pip-audit (Python project detected) — pip install pip-audit")

    # --- Rust ---
    if (root / "Cargo.toml").exists():
        ran_any = True
        if shutil.which("cargo") and run(["cargo", "audit", "--version"], root) == 0:
            vulns |= run(["cargo", "audit"], root) != 0
        else:
            missing.append("cargo-audit (Rust project detected) — cargo install cargo-audit")

    # --- Go ---
    if (root / "go.mod").exists():
        ran_any = True
        if shutil.which("govulncheck"):
            vulns |= run(["govulncheck", "./..."], root) != 0
        else:
            missing.append("govulncheck (Go project detected) — "
                           "go install golang.org/x/vuln/cmd/govulncheck@latest")

    return ran_any, vulns, missing


def main(argv=None, root=None):
    argv = sys.argv[1:] if argv is None else argv
    strict = "--strict" in argv
    root = Path(root) if root else Path.cwd()

    ran_any, vulns, missing = audit(root)

    if not ran_any:
        print("No supported manifest found "
              "(package.json, pyproject.toml, requirements.txt, Cargo.toml, go.mod).")
        return 0

    if missing:
        print("\nMISSING AUDIT TOOLS" + (" (strict: failing)" if strict else " (advisory)") + ":")
        for m in missing:
            print(f"  - {m}")

    if vulns:
        print("\nRESULT: VULNERABILITIES REPORTED")
        return 1
    if missing:
        print("\nRESULT:", "tools missing" if strict else "tools missing (advisory — exit 0)")
        return 2 if strict else 0
    print("\nRESULT: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
