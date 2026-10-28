---
name: security-review
description: "Review security-sensitive changes or a requested security scope using evidence and applicable scanners."
---

# security-review

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Establish scope and inspect trust boundaries, authorization, input handling, SQL/shell/path construction, secrets, deserialization, network and crypto as relevant.
2. Run the installed secret_scan.py for applicable code/config changes. Run dependency_audit.py --strict for changed manifests/locks or a requested/current audit; required missing tools are unverified.
3. Check scanner scope before trusting it: include task commits, staged/unstaged and new files in the review. Scanner success does not prove all scope was scanned.
4. Use project security CI/SAST where configured. Report findings with concrete path, impact and remediation; never copy secrets into output or memory.
5. Unresolved critical/high findings block readiness. Apply fixes only within authorized scope and reverify them.
