# Release Process

This document defines the exact steps for creating a versioned release of AlgoEdge.

---

## Release Types

| Type | When | Example |
|------|------|---------|
| Snapshot | Before any major structural change | `v0.1.0-phase1-snapshot` |
| Patch | Bug fix, dependency update, doc change | `v0.1.1` |
| Minor | New feature, new asset, new strategy | `v0.2.0` |
| Major | Breaking API change, architecture overhaul | `v1.0.0` |
| Pre-release | Testing a major milestone | `v0.3.0-beta.1`, `v1.0.0-rc.1` |

---

## Release Checklist

### Step 1 — Feature Freeze (1 day before release)

```bash
# No new features merged after this point
# Only bug fixes and documentation changes allowed
git checkout develop
git pull origin develop
```

- [ ] All planned features for this version are merged into `develop`
- [ ] No open PRs targeting this release are pending review
- [ ] All CI checks pass on `develop`

---

### Step 2 — Create Release Branch

```bash
git checkout develop
git pull origin develop
git checkout -b release/vX.Y.Z
```

---

### Step 3 — Prepare Release

```bash
# 3a. Update CHANGELOG.md
#     - Move items from [Unreleased] to [X.Y.Z] - YYYY-MM-DD
#     - Add migration notes if applicable
# Edit CHANGELOG.md

# 3b. Run full test suite
pytest tests/ --cov=src --cov-report=term-missing
# Must pass with coverage ≥ target for this phase

# 3c. Run backtest to confirm no regression
python3 backtest.py
# Document results in PR description

# 3d. Run walk-forward validation
python3 walk_forward.py
# Document stability score in PR description

# 3e. Verify all entry points run cleanly
python3 main.py         # Ctrl-C after data fetch
python3 backtest.py
python3 validation.py
python3 walk_forward.py

# 3f. Check for any secrets accidentally staged
git diff --cached | grep -E "token|secret|key|password" --color
# Must return empty
```

---

### Step 4 — Merge Release Branch to Main

```bash
# Open PR: release/vX.Y.Z → main
# PR title: "release: vX.Y.Z"
# Must be reviewed by lead developer

# After approval, merge with merge commit (not squash — preserve history)
git checkout main
git merge --no-ff release/vX.Y.Z -m "release: vX.Y.Z"
git push origin main
```

---

### Step 5 — Tag the Release

```bash
git tag -a vX.Y.Z -m "release: vX.Y.Z

[one paragraph summary of what's in this release]

Key changes:
- 
- 

Technical debt resolved: TD-XX, TD-YY
"
git push origin vX.Y.Z
```

---

### Step 6 — Back-Merge to Develop

```bash
# Keep develop in sync with any release-branch changes
git checkout develop
git merge main
git push origin develop
```

---

### Step 7 — Cleanup

```bash
git branch -d release/vX.Y.Z
git push origin --delete release/vX.Y.Z
```

---

## Snapshot Releases (Pre-Change Safety Tags)

Used before any large structural change (cleanup, refactoring, architecture migration).

```bash
# From current state of main (or working branch)
git add -A
git commit -m "chore: snapshot before <description>"
git tag -a v0.1.0-phase1-snapshot -m "Snapshot: Phase 1 complete state before cleanup"
git push origin v0.1.0-phase1-snapshot
```

Snapshot tags are permanent rollback points. Never delete them.

---

## Hotfix Process

For critical bugs discovered in production (live trading mode).

```bash
# 1. Branch from main (not develop)
git checkout main
git checkout -b hotfix/vX.Y.Z-description

# 2. Apply minimal fix
# 3. Update CHANGELOG.md with patch entry
# 4. Tag and merge to BOTH main AND develop

git checkout main
git merge --no-ff hotfix/vX.Y.Z-description
git tag -a vX.Y.Z -m "hotfix: [description]"
git push origin main vX.Y.Z

git checkout develop
git merge hotfix/vX.Y.Z-description
git push origin develop

git branch -d hotfix/vX.Y.Z-description
```

---

## Rollback Procedure

### From a Tagged Release

```bash
# See available tags
git tag -l

# Check out a previous release
git checkout v0.1.0

# Or hard reset main to a previous tag (only if release was faulty)
git checkout main
git reset --hard v0.1.0
git push origin main --force-with-lease   # requires team agreement
```

### From a Snapshot

```bash
# Roll back to pre-cleanup snapshot
git checkout v0.1.0-phase1-snapshot

# If already on main, reset
git checkout main
git reset --hard v0.1.0-phase1-snapshot
```

### Emergency: Recover a Deleted File

```bash
git show v0.1.0-phase1-snapshot:path/to/file.py > recovered_file.py
```

---

## Live Trading Release Gate

Before any release is deployed to live trading (Phase 3+), the following gates must all pass:

| Gate | Requirement |
|------|-------------|
| Walk-forward | Consistency score ≥ 60, PASS rate ≥ 60% |
| Out-of-sample | Status = PASS |
| Paper trading | Minimum 5 trading days at positive expectancy |
| Kill switch | Manually tested and confirmed working |
| Test coverage | ≥ 80% |
| Secrets audit | `git log --all -p | grep -E "token|secret|key"` returns empty |
| Dependency lock | `requirements.txt` pinned to exact versions |

---

*Last updated: 2026-06-04*
