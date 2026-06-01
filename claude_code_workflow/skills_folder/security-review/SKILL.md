---
description: "Manual workflow: perform security-focused review of current diff or requested area, backed by automated secret + dependency scans."
---

# /security-review

Use when the user explicitly invokes `/security-review`, and automatically when a
change touches security-sensitive code (see **Mandatory triggers**).

Use the `security-reviewer` subagent.

---

## 1. Automated scans (run first)

```bash
python3 .claude/scripts/secret_scan.py        # secrets in the diff (gitleaks + regex fallback)
python3 .claude/scripts/dependency_audit.py   # dependency vulnerabilities for the detected stack
semgrep scan --config "p/security-audit"      # SAST — code-level vuln patterns (if semgrep installed)
```

Report each as `Passed` / `Findings` / `Not run (reason)`. Do not claim a scan
passed if it did not run. If a tool is missing, say so and fall back to manual review.

---

## 2. Manual review

Check:
- auth and authorization (missing checks, privilege escalation, IDOR);
- secrets / credentials / sensitive data in code or logs;
- SQL / query injection;
- shell / command injection;
- path traversal and unsafe filesystem access;
- SSRF and outbound network calls;
- unsafe deserialization;
- crypto misuse (weak algorithms, hardcoded keys, missing verification);
- dependency / config risks;
- user input validation and output encoding.

---

## Mandatory triggers

A security review is **required** (not optional) before `/pr` when the diff touches any of:
auth/permissions, secrets/credentials, SQL/query construction, shell execution,
filesystem paths, deserialization, external network calls, crypto, user-input handling,
or dependency/config changes.

If triggered and skipped — `/pr` pre-flight must fail.

---

## Output

Do not modify code unless explicitly asked. Produce findings as:

```md
### Security review

#### Automated scans
- secret_scan: [Passed / Findings / Not run — reason]
- dependency_audit: [Passed / Findings / Not run — reason]

#### Findings
| Severity | Issue | Location | Evidence | Fix |
|---|---|---|---|---|
| Critical/High/Medium/Low | ... | file:line | ... | ... |

#### Residual risks
[anything not fully mitigated]

#### Verdict
Clear to proceed / Must fix before PR
```
