#!/usr/bin/env python3
"""Install one adapter of the kit into a target project, idempotently.

Every installed file is recorded with its hash in .agent-workflow/kit.json. On the
next run that record tells a kit-owned file (same hash: safe to update) from one
the user edited (different hash: a conflict, left alone and reported).

    python3 -B kit/install.py --target /path/to/project --adapter codex
    python3 -B kit/install.py --target . --adapter codex --dry-run

Exit codes: 0 installed (possibly with conflicts), 1 a conflict or a failed check,
2 bad arguments. Conflicts never block the rest of the installation.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
MANIFEST = Path(".agent-workflow") / "kit.json"

# Adapter name -> (kit folder, host directories). One entry per adapter; the
# scripts, skills and the entry file are the only things that differ between hosts.
ADAPTERS = {
    "codex": {"folder": "codex_workflow", "skills": ".agents/skills",
              "scripts": ".codex/scripts", "entry": "AGENTS.md"},
    "claude": {"folder": "claude_code_workflow", "skills": ".claude/skills",
               "scripts": ".claude/scripts", "entry": "CLAUDE.md"},
    "cursor": {"folder": "cursor_workflow", "skills": ".cursor/skills",
               "scripts": ".cursor/scripts", "entry": ".cursor/rules/00-global.mdc"},
    "zcode": {"folder": "glm_workflow", "skills": ".zcode/skills",
              "scripts": ".zcode/scripts", "entry": "AGENTS.md"},
    # OpenCode has no skills or scripts to place: its roles and rights are
    # generated into a single config by opencode_workflow/run.py, so the installer
    # ships that generator and its prompts instead of a host-specific layout.
    "opencode": {"folder": "opencode_workflow", "skills": None,
                 "scripts": None, "entry": None},
    # Antigravity reads agents from .agents/agents/<name>/agent.md, not .gemini/agents/.
    "antigravity": {"folder": "antigravity_workflow", "skills": ".agents/skills",
                    "scripts": ".agents/scripts", "entry": "AGENTS.md"},
}

# Paths a project owns: never overwritten once the project has its own version.
# On a fresh install the kit still seeds checks.json, or run_checks.py has nothing
# to read and fails on the first call.
PROJECT_OWNED = {"quality.yml"}
SEEDED = {"checks.json"}

# Minimal project checks: the kit's own tests do not belong here, they test the kit.
# A project fills this in with its own commands.
CHECKS_TEMPLATE = {
    "checks": [
        {"id": "code-map",
         "command": ["python3", "-B", ".agent-workflow/evals/check_code_map.py"],
         "cwd": "."},
    ],
}


def sha256(data):
    """Return the hex digest of a file's bytes."""
    return hashlib.sha256(data).hexdigest()


def plan(adapter, kit=KIT):
    """Map every destination path inside the target to its source bytes."""
    spec = ADAPTERS[adapter]
    base = kit / spec["folder"]
    files = {}

    def add(source, relative):
        if source.is_file():
            files[Path(relative)] = source.read_bytes()

    files[Path(".agent-workflow/checks.json")] = (json.dumps(CHECKS_TEMPLATE, indent=2) + "\n").encode()

    # Shared rules go to .agent-workflow/ for every adapter.
    for source in sorted((base / "common").rglob("*")):
        if source.is_file():
            name = source.relative_to(base / "common").as_posix()
            if name not in PROJECT_OWNED:
                add(source, Path(".agent-workflow") / name)

    # A project needs the map check even on a fresh install: run_checks.py reads
    # checks.json on the first call, and the template above points at this file.
    add(kit / "evals" / "check_code_map.py", ".agent-workflow/evals/check_code_map.py")

    # OpenCode carries no common/ folder: run.py generates the config from the
    # kit's own prompts, so the installer places the generator and its inputs.
    if spec["skills"] is None:
        for source in sorted(base.rglob("*")):
            if source.is_file() and "__pycache__" not in source.parts:
                add(source, Path(".agent-workflow/opencode") / source.relative_to(base))
        return files
    add(base / "DEFINITION_OF_DONE.md", "DEFINITION_OF_DONE.md")
    add(base / spec["entry"].replace(".cursor/rules/", "rules_folder/"),
        spec["entry"]) if adapter == "cursor" else add(base / spec["entry"], spec["entry"])
    for source in sorted((base / "skills_folder").rglob("*")):
        if source.is_file():
            add(source, Path(spec["skills"]) / source.relative_to(base / "skills_folder"))
    for source in sorted((base / "scripts_folder").rglob("*")):
        if source.is_file():
            add(source, Path(spec["scripts"]) / source.relative_to(base / "scripts_folder"))
    # Antigravity ships worker roles as .agents/agents/<name>/agent.md; Claude's
    # agents_folder is an optional library.
    roles = base / "agents_folder"
    if roles.is_dir() and adapter in {"zcode", "antigravity"}:
        for source in sorted(roles.glob("*.md")):
            if source.name != "README.md":
                if adapter == "antigravity":
                    add(source, Path(".agents/agents") / source.stem / "agent.md")
                else:
                    add(source, Path(".zcode/agents") / source.name)
    if adapter == "claude":
        swarm = sorted(roles.glob("swarm-*.md")) if roles.is_dir() else []
        for source in swarm:
            add(source, Path(".claude/agents") / source.name)
    return files


def load_manifest(target):
    """Read the manifest of a previous run, or an empty one."""
    path = target / MANIFEST
    if not path.is_file():
        return {"files": {}}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {"files": {}}


def classify(target, files, previous):
    """Split destinations into create, update and conflict by recorded hash."""
    result = {"create": [], "update": [], "conflict": [], "same": []}
    for relative, data in sorted(files.items()):
        digest = sha256(data)
        destination = target / relative
        recorded = previous["files"].get(relative.as_posix())
        if not destination.exists():
            result["create"].append(relative)
        elif destination.is_file() and sha256(destination.read_bytes()) == digest:
            result["same"].append(relative)
        elif recorded is None:
            # Present but never installed by us: the user's own file.
            result["conflict"].append(relative)
        elif recorded == sha256(destination.read_bytes()):
            result["update"].append(relative)
        else:
            result["conflict"].append(relative)
    return result


def apply(target, files, actions, dry_run=False):
    """Write the planned files and return the new manifest entries."""
    written = {}
    for relative in actions["create"] + actions["update"]:
        data = files[relative]
        written[relative.as_posix()] = sha256(data)
        if dry_run:
            continue
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    for relative in actions["same"]:
        written[relative.as_posix()] = sha256(files[relative])
    return written


def main():
    """Install one adapter and print what happened."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="Project to install into")
    parser.add_argument("--adapter", choices=sorted(ADAPTERS), required=True)
    parser.add_argument("--dry-run", action="store_true", help="Report without writing")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON")
    args = parser.parse_args()

    target = args.target.expanduser().resolve()
    if not target.is_dir():
        parser.error(f"--target must be a directory: {target}")

    files = plan(args.adapter)
    previous = load_manifest(target)
    actions = classify(target, files, previous)
    written = apply(target, files, actions, dry_run=args.dry_run)

    # Keep entries for files we did not touch this run, so a later run can still
    # tell a kit file from a user file. A conflict keeps its recorded hash too:
    # dropping it would make the next run forget the file was ever ours and stop
    # reporting it as a conflict.
    merged = {**previous["files"], **written}

    version = (KIT / "VERSION").read_text(encoding="utf-8").strip()
    if not args.dry_run:
        manifest = target / MANIFEST
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps(
            {"kit_version": version, "adapter": args.adapter, "files": merged},
            indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report = {
        "adapter": args.adapter, "kit_version": version, "dry_run": args.dry_run,
        "created": [p.as_posix() for p in actions["create"]],
        "updated": [p.as_posix() for p in actions["update"]],
        "unchanged": len(actions["same"]),
        "conflicts": [p.as_posix() for p in actions["conflict"]],
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        state = " (dry run)" if args.dry_run else ""
        print(f"{args.adapter} {version}{state}: "
              f"{len(report['created'])} created, {len(report['updated'])} updated, "
              f"{report['unchanged']} unchanged, {len(report['conflicts'])} conflicts")
        for path in report["conflicts"]:
            print(f"  conflict: {path} — kept as is, resolve before declaring done")
        if not args.dry_run:
            print(f"  manifest: {MANIFEST}")
    return 1 if report["conflicts"] else 0


if __name__ == "__main__":
    sys.exit(main())
