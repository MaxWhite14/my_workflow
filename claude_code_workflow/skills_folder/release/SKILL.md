---
description: "Manual workflow: prepare release checklist, SemVer bump, changelog, rollback plan, and final validation."
---

# /release

Use when the user explicitly invokes `/release`. Use the `release-manager` subagent.

## 1. Version bump (SemVer)

Follow [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

- **MAJOR** — breaking changes: removed/renamed public API, incompatible behavior, data-format changes requiring migration.
- **MINOR** — backward-compatible new functionality, new endpoints/flags, deprecations (still working).
- **PATCH** — backward-compatible bug fixes, internal-only changes, doc/build fixes.

Pre-release: `-alpha.N` / `-beta.N` / `-rc.N`. Determine the bump from the diff and the
changelog since the last tag; state the reasoning. Update the version source of truth
(`package.json`, `pyproject.toml`, `Cargo.toml`, `VERSION`, etc.).

## 2. Changelog

Group entries under the new version and today's date: Added / Changed / Fixed / Deprecated /
Removed / Security. Keep it human; link issues/PRs where relevant.

## 3. Release checklist

- [ ] Version bumped per SemVer with stated reasoning.
- [ ] Changelog updated.
- [ ] Tests / lint / typecheck / build pass.
- [ ] Security: `secret_scan.py` + `dependency_audit.py` clean (or risks accepted).
- [ ] Migration steps documented (if MAJOR or data/schema change).
- [ ] Rollback plan written (below).

## 4. Rollback plan (required)

State explicitly how to undo this release if it fails in production:

- revert/redeploy: previous tag/version to roll back to;
- data: are migrations reversible? down-migration or backup/restore steps;
- feature flags: can the change be disabled without a redeploy?
- blast radius: what breaks if rolled back, and who to notify.

If a change is irreversible, say so loudly and require explicit sign-off.

## 5. Output

```md
## Release plan

### Version: X.Y.Z  (was A.B.C — bump: MAJOR/MINOR/PATCH because …)
### Changelog entry
### Checklist status
### Migration steps (if any)
### Rollback plan
### Validation commands + status
```

Do not publish or tag unless explicitly asked.
