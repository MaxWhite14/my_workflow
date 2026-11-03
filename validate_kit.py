#!/usr/bin/env python3
"""Check metadata, references and generated parity across all three kits."""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETS = {name: ROOT / folder for name, folder in (
    ("claude", "claude_code_workflow"), ("cursor", "cursor_workflow"),
    ("codex", "codex_workflow"))}
errors = []


def err(message):
    errors.append(message)


def skill_names(base):
    names = set()
    for folder in sorted((base / "skills_folder").glob("*")):
        if not folder.is_dir():
            continue
        names.add(folder.name)
        path = folder / "SKILL.md"
        if not path.exists():
            err(f"{folder}: missing SKILL.md")
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n(.*)", text, re.S)
        if not match:
            err(f"{path}: missing frontmatter")
            continue
        fields = dict(re.findall(r"^(name|description):\s*(.+)$", match[1], re.M))
        if fields.get("name") != folder.name or not fields.get("description", "").strip(' "\''):
            err(f"{path}: name/description missing or invalid")
        body = match[2]
        # Check a procedure, not a minimum amount of prose.
        if not re.search(r"^## Procedure\n\S", body, re.M) or re.search(r"\[TODO[^\]]*\]", body):
            err(f"{path}: unfinished skill stub / missing procedure")
    return names


def check_links(path):
    text = path.read_text(encoding="utf-8")
    for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        if "://" in link or link.startswith("#"):
            continue
        target = link.split("#", 1)[0]
        if not (path.parent / target).exists():
            err(f"{path}: broken local reference {target}")


def main():
    errors.clear()
    for name in ("VERSION", "CHANGELOG.md", "LICENSE", "README.md", "sync_kit.py",
                 "shared/WORKFLOW.md", "shared/DEFINITION_OF_DONE.md",
                 "shared/QUALITY.md", "shared/scripts/run_checks.py",
                 "shared/SKILL_ROUTING.md", "shared/profiles/ml-backend.md",
                 "shared/scripts/skill_catalog.py", "shared/SWARM.md",
                 "shared/WORK.md", "shared/VERIFICATION.md", "shared/MEMORY.md"):
        if not (ROOT / name).is_file():
            err(f"missing kit file: {name}")
    if (ROOT / "README_FINAL.md").exists():
        err("README_FINAL.md exists — use one root README")
    workflow = ROOT / "shared/WORKFLOW.md"
    if workflow.is_file() and "SWARM.md" not in workflow.read_text(encoding="utf-8"):
        err("shared/WORKFLOW.md does not reference the swarm policy (SWARM.md)")
    # The agreement is loaded every session; details are read only via its pointers.
    for detail in ("WORK.md", "VERIFICATION.md", "MEMORY.md"):
        if workflow.is_file() and f"`.agent-workflow/{detail}`" not in workflow.read_text(encoding="utf-8"):
            err(f"shared/WORKFLOW.md does not point to its details ({detail})")
    canonical = skill_names(ROOT / "shared")
    for name, base in SETS.items():
        if not base.is_dir():
            err(f"missing set: {name}")
        names = skill_names(base)
        if canonical - names:
            err(f"skills missing in {name}: {sorted(canonical - names)}")
        if names - canonical:
            err(f"skills only in {name}: {sorted(names - canonical)}")
        for script in ("secret_scan.py", "dependency_audit.py"):
            if not (base / "scripts_folder" / script).exists():
                err(f"{name}: missing {script}")
        for path in base.rglob("*"):
            if path.suffix not in {".md", ".mdc"} or path.name == "plan.md":
                continue
            text = path.read_text(encoding="utf-8")
            for obsolete in (r"commands_folder", r"\.claude/commands", r"(?<![\w/])/review(?![\w-])"):
                if re.search(obsolete, text):
                    err(f"{path}: obsolete mechanism {obsolete}")
    settings = SETS["claude"] / "settings_folder/settings.json"
    try:
        data = json.loads(settings.read_text(encoding="utf-8"))
        if not all(key in data for key in ("permissions", "hooks")):
            err("settings.json missing hooks/permissions")
    except (OSError, ValueError):
        err("settings.json missing or invalid")
    for path in (SETS["cursor"] / "rules_folder").glob("*.mdc"):
        if not re.match(r"^---\n.*?\n---\n", path.read_text(), re.S):
            err(f"{path}: missing frontmatter")
    if (ROOT / "sync_kit.py").exists():
        spec = importlib.util.spec_from_file_location("kit_sync_check", ROOT / "sync_kit.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        try:
            for path in module.sync(ROOT, check=True):
                err(f"generated content drift: {path}")
        except OSError as exc:
            err(f"cannot verify generated copies: {exc}")
    for path in [ROOT / "README.md", *(ROOT / "shared").rglob("*.md")]:
        if path.exists():
            check_links(path)
    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} errors")
        return 1
    print(f"OK: kit is consistent; {len(canonical)} skills x {len(SETS)} tools")
    return 0


if __name__ == "__main__":
    sys.exit(main())
