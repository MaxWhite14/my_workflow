---
name: debug
description: "Diagnose a reported failure and, when requested, fix its cause with regression evidence."
---

# debug

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Reproduce the exact failure or state why reproduction is unavailable. Inspect the failing path and callers.
2. Form evidence-based hypotheses; use the cheapest discriminating probe. Send scouts to map callers and configuration, and independent checkers to run discriminating probes for competing hypotheses in parallel; the head weighs their evidence. Record rejected approaches in the task checkpoint when useful.
3. State the supported cause. A diagnosis-only request ends with findings and proposed next action.
4. When fixing is authorized, make a minimal correction and add a meaningful regression test. Demonstrate failure before and success after when feasible.
5. Exercise the original scenario and affected surrounding behavior. Remove temporary probes; review and checkpoint under the shared agreement.
