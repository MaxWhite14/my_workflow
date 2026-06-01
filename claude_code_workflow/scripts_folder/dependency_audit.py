#!/usr/bin/env python3
"""Run dependency vulnerability audit for the detected stack.

Detects the package manager from lockfiles/manifests and runs the matching
audit command if the tool is available. Advisory: missing tools are reported,
not treated as failure.

Exit code: 0 = clean / nothing to audit, 1 = vulnerabilities reported,
2 = tools missing for a detected stack.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()


def run(cmd):
    print(f"$ {' '.join(cmd)}")
    res = subprocess.run(cmd, text=True, capture_output=True)
    print(res.stdout or res.stderr or "(no output)")
    return res.returncode


def main():
    ran_any = False
    vulns = False
    missing = []

    # --- Node ---
    if (ROOT / "package.json").exists():
        ran_any = True
        if (ROOT / "pnpm-lock.yaml").exists() and shutil.which("pnpm"):
            vulns |= run(["pnpm", "audit"]) != 0
        elif (ROOT / "yarn.lock").exists() and shutil.which("yarn"):
            vulns |= run(["yarn", "npm", "audit"]) != 0
        elif shutil.which("npm"):
            vulns |= run(["npm", "audit"]) != 0
        else:
            missing.append("npm/pnpm/yarn (Node project detected)")

    # --- Python ---
    if (ROOT / "pyproject.toml").exists() or (ROOT / "requirements.txt").exists():
        ran_any = True
        if shutil.which("pip-audit"):
            vulns |= run(["pip-audit"]) != 0
        else:
            missing.append("pip-audit (Python project detected) — pip install pip-audit")

    # --- Rust ---
    if (ROOT / "Cargo.toml").exists():
        ran_any = True
        if shutil.which("cargo") and run(["cargo", "audit", "--version"]) == 0:
            vulns |= run(["cargo", "audit"]) != 0
        else:
            missing.append("cargo-audit (Rust project detected) — cargo install cargo-audit")

    # --- Go ---
    if (ROOT / "go.mod").exists():
        ran_any = True
        if shutil.which("govulncheck"):
            vulns |= run(["govulncheck", "./..."]) != 0
        else:
            missing.append("govulncheck (Go project detected) — go install golang.org/x/vuln/cmd/govulncheck@latest")

    if not ran_any:
        print("No supported manifest found (package.json, pyproject.toml, requirements.txt, Cargo.toml, go.mod).")
        return 0

    if missing:
        print("\nMISSING AUDIT TOOLS:")
        for m in missing:
            print(f"  - {m}")

    print("\nRESULT:", "VULNERABILITIES REPORTED" if vulns else ("tools missing" if missing else "clean"))
    if vulns:
        return 1
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
