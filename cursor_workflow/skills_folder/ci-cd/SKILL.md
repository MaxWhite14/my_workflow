---
name: ci-cd
description: "Manual workflow: create or update CI/CD, Docker, deployment, and check pipelines."
---

# /ci-cd

Use when the user explicitly invokes `/ci-cd <goal>`.

Do:
1. Inspect existing CI/CD and commands.
2. Use project package manager.
3. Add or update lint/test/build jobs.
4. Add a **security job**: secret scanning and dependency audit on every PR.
   - secret scan: `gitleaks` (or `python3 .cursor/scripts/secret_scan.py` as fallback);
   - dependency audit: `python3 .cursor/scripts/dependency_audit.py` (or native `npm audit` / `pip-audit` / `cargo audit` / `govulncheck`).
   - fail the pipeline on secret findings; surface dependency vulns as required.
5. Avoid secrets in repo; use the CI secret store.
6. Update `.env.example` if needed.
7. Document validation and rollback.
