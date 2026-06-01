#!/usr/bin/env python3
"""Validate the AI Dev Workflow Kit for internal consistency.

Checks both claude_code_workflow/ and cursor_workflow/:
  1. every skill has SKILL.md with frontmatter (description; name for cursor);
  2. claude and cursor expose the SAME set of skill names (parity);
  3. no active file references removed mechanisms (commands_folder, .claude/commands)
     or the obsolete standalone /review command;
  4. security scripts referenced by the workflow actually exist;
  5. cursor rules (.mdc) all have frontmatter.

plan.md is treated as a historical design document and is excluded from the
drift checks (it documents how the kit was designed, not the live config).

Exit code: 0 = all good, 1 = problems found.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETS = {
    "claude": ROOT / "claude_code_workflow",
    "cursor": ROOT / "cursor_workflow",
}
EXCLUDE_NAMES = {"plan.md"}
REQUIRED_SCRIPTS = ["secret_scan.py", "dependency_audit.py"]

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def has_frontmatter(text):
    return bool(re.match(r"^---\n.*?\n---\n", text, re.DOTALL))


def frontmatter_block(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    return m.group(1) if m else ""


def skill_names(base):
    sf = base / "skills_folder"
    if not sf.is_dir():
        return set()
    names = set()
    for d in sorted(sf.iterdir()):
        if not d.is_dir():
            continue
        sk = d / "SKILL.md"
        if not sk.exists():
            err(f"[{base.name}] skill '{d.name}' has no SKILL.md")
            continue
        txt = sk.read_text(encoding="utf-8")
        if not has_frontmatter(txt):
            err(f"[{base.name}] {d.name}/SKILL.md missing frontmatter")
        else:
            fm = frontmatter_block(txt)
            if "description:" not in fm:
                err(f"[{base.name}] {d.name}/SKILL.md frontmatter missing 'description:'")
            if base.name == "cursor_workflow" and "name:" not in fm:
                err(f"[{base.name}] {d.name}/SKILL.md frontmatter missing 'name:'")
        names.add(d.name)
    return names


def check_drift(base):
    patterns = [
        (r"commands_folder", "reference to removed commands_folder"),
        (r"\.claude/commands", "reference to removed .claude/commands"),
        (r"/review(?![\w-])", "obsolete standalone /review (use /pr-review or /review-code)"),
    ]
    for path in base.rglob("*"):
        if path.is_dir() or path.suffix not in {".md", ".mdc"}:
            continue
        if path.name in EXCLUDE_NAMES:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in patterns:
            for m in re.finditer(pat, text):
                # allow 'code review', 'diff review', 'security review' phrasings:
                # those don't match the /review pattern since it requires a leading slash.
                line = text[: m.start()].count("\n") + 1
                err(f"[{base.name}] {path.relative_to(ROOT)}:{line} — {desc}")


def check_scripts(base):
    sf = base / "scripts_folder"
    for s in REQUIRED_SCRIPTS:
        if not (sf / s).exists():
            err(f"[{base.name}] missing security script: scripts_folder/{s}")


def check_cursor_rules():
    rf = SETS["cursor"] / "rules_folder"
    if not rf.is_dir():
        return
    for mdc in sorted(rf.glob("*.mdc")):
        if not has_frontmatter(mdc.read_text(encoding="utf-8")):
            err(f"[cursor_workflow] rules/{mdc.name} missing frontmatter")


def check_required_files():
    for name in ("VERSION", "CHANGELOG.md"):
        if not (ROOT / name).exists():
            err(f"missing kit file: {name}")
    for base in SETS.values():
        if base.is_dir() and not (base / "DEFINITION_OF_DONE.md").exists():
            err(f"[{base.name}] missing DEFINITION_OF_DONE.md")


def main():
    for base in SETS.values():
        if not base.is_dir():
            err(f"missing set: {base.name}")
            continue
        check_drift(base)
        check_scripts(base)

    check_required_files()

    claude_names = skill_names(SETS["claude"])
    cursor_names = skill_names(SETS["cursor"])
    only_claude = claude_names - cursor_names
    only_cursor = cursor_names - claude_names
    if only_claude:
        warn(f"skills only in claude: {sorted(only_claude)}")
    if only_cursor:
        warn(f"skills only in cursor: {sorted(only_cursor)}")

    check_cursor_rules()

    print(f"skills: claude={len(claude_names)} cursor={len(cursor_names)}")
    if warnings:
        print("\nWARNINGS:")
        for w in warnings:
            print(f"  ! {w}")
    if errors:
        print("\nERRORS:")
        for e in errors:
            print(f"  ✖ {e}")
        print(f"\nFAILED: {len(errors)} error(s)")
        return 1
    print("\nOK: kit is consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
