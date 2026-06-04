# Project Governance Report
**Product:** AlgoEdge Trading Platform  
**Date:** 2026-06-04  
**Status:** Active — enforced from Phase 0 onwards

---

## 1. Branching Model

### Model: GitHub Flow + Release Branches

A simplified trunk-based model with a protected `main` and a long-lived `develop` integration branch.

```
main ──────────────────────────────────────────────────► production
       ↑                    ↑                    ↑
       │ merge              │ merge              │ merge
       │                    │                    │
develop ────────────────────────────────────────────────► integration
         ↑        ↑        ↑        ↑        ↑
         │        │        │        │        │
      feat/A  fix/B    cleanup/C  feat/D  chore/E
      (branch)  (branch) (branch) (branch) (branch)
```

### Branch Hierarchy and Rules

| Branch | Protected | Who Merges | Merge Strategy | Notes |
|--------|----------|-----------|----------------|-------|
| `main` | Yes — no direct push | Lead developer via PR | Merge commit (`--no-ff`) | Every merge = a release |
| `develop` | No | Any approved PR | Squash merge | Integration target |
| `feature/*` | No | Author opens PR → develop | Squash | Short-lived |
| `fix/*` | No | Author opens PR → develop | Squash | Short-lived |
| `cleanup/*` | No | Author opens PR → develop | Squash | Short-lived |
| `release/vX.Y.Z` | No | Lead → main + develop | Merge commit | Release prep only |
| `hotfix/vX.Y.Z-*` | No | Lead → main + develop | Merge commit | Critical prod fixes |

### Branch Lifetime Policy

- Feature, fix, cleanup, chore branches: deleted after merging (≤ 2 weeks)
- Release branches: deleted after merging to main and develop (≤ 1 week)
- Hotfix branches: deleted after merging (≤ 24 hours)
- Never leave stale branches older than 30 days — they indicate abandoned work

---

## 2. Commit Standards

### Standard: Conventional Commits v1.0.0

Full specification: https://www.conventionalcommits.org/en/v1.0.0/

### Type → Semantic Version Impact

| Commit Type | SemVer Bump | Example |
|-------------|-------------|---------|
| `feat` | MINOR | `feat(data): add CoinDCX OHLCV provider` |
| `fix` | PATCH | `fix(risk): wire update_balance in trading cycle` |
| `refactor` | None | `refactor(strategy): extract strategy ABC` |
| `docs` | None | `docs: update architecture diagram` |
| `chore` | None | `chore: pin dependencies to exact versions` |
| `cleanup` | None | `cleanup: remove root-level duplicate Python files` |
| `test` | None | `test(risk_guard): add unit tests for cooldown engine` |
| `BREAKING CHANGE` | MAJOR | Any commit with footer `BREAKING CHANGE: ...` |

### Commit Message Quality Gates

All commits to `main` and `develop` must satisfy:

1. Type prefix matches the allowed types above
2. Summary ≤ 72 characters
3. Present tense ("add feature", not "added feature")
4. No period at end of summary
5. Body (if present) explains *why*, not *what*
6. References TD items when applicable (`Fixes TD-11`)
7. References issues/tickets when applicable (`Closes #42`)

---

## 3. Pull Request Standards

### Minimum Requirements Before Opening a PR

- [ ] Branch is up to date with target branch (`git rebase develop`)
- [ ] Local checks pass: `black . && ruff check . && pytest tests/ -q`
- [ ] No secrets in diff: `git diff origin/develop | grep -iE "token|secret|key|password"` returns empty
- [ ] CHANGELOG.md updated under `[Unreleased]`
- [ ] PR description filled using the template in `CONTRIBUTING.md`

### Review Requirements by Change Type

| Change Type | Required Reviewers | Additional Requirements |
|-------------|-------------------|------------------------|
| Documentation only | 1 | — |
| Config, tooling, chore | 1 | — |
| Application feature | 1 | Tests included |
| Bug fix | 1 | Root cause described in PR |
| Risk layer changes | **2** | Backtest results attached |
| Execution layer changes | **2** | Backtest results attached |
| Position sizing changes | **2** | Backtest + numerical verification |
| Release PR | **2** | Full checklist in `RELEASE_PROCESS.md` complete |

### PR Size Guidelines

| Lines Changed | Classification | Action |
|--------------|---------------|--------|
| < 200 lines | Small | Review same day |
| 200–500 lines | Medium | Review within 24 hours |
| 500–1000 lines | Large | Consider splitting |
| > 1000 lines | Too large | Must split before review |

### Merge Strategy

- `develop` ← feature/fix/cleanup: **squash merge** (clean linear history)
- `main` ← release: **merge commit** (preserve release context)
- `develop` ← hotfix back-merge: **merge commit** (preserve fix context)

### Forbidden Merge Patterns

- No force push to `main` or `develop` without team agreement
- No merging unreviewed PRs (self-merge)
- No merging on Friday afternoon or Saturday (financial system safety)
- No merging while live trading is active on affected modules

---

## 4. Release Tagging Approach

### Semantic Versioning: `MAJOR.MINOR.PATCH[-LABEL.N]`

```
MAJOR  — Breaking change to strategy behavior, API contract, or config schema
MINOR  — New asset, new strategy, new execution mode, new data provider
PATCH  — Bug fix, dependency pin, documentation correction
LABEL  — alpha | beta | rc (release candidate)
N      — Incrementing number within a pre-release series
```

### Tag Types

| Tag Pattern | Purpose | Permanent? |
|-------------|---------|-----------|
| `v0.1.0-phase1-snapshot` | Safety snapshot before cleanup | Yes — never delete |
| `v0.1.0` | Phase 0 cleanup complete | Yes |
| `v0.2.0-alpha.1` | Early Phase 1 dev tag | Optional |
| `v0.2.0` | Phase 1 complete | Yes |
| `v1.0.0-rc.1` | Live trading release candidate | Yes |
| `v1.0.0` | First production live trading release | Yes — major milestone |

### Tag Annotation Format

```bash
git tag -a v0.2.0 -m "release: v0.2.0 — Phase 1 Foundation Refactor

Summary:
  Multi-module migration to src/ structure, Strategy and Broker ABCs,
  SQLite persistence, 70%+ test coverage, critical bug fixes.

Technical debt resolved: TD-06, TD-07, TD-09, TD-11, TD-12, TD-13,
  TD-14, TD-15, TD-16, TD-17, TD-18, TD-20, TD-21

Backtest validation (XAUUSD 60d):
  Win rate: XX% | Profit factor: X.XX | Max DD: X.X%

Walk-forward stability: XX.XX | Status: [System Status]
"
```

### Version Milestones Roadmap

| Version | What It Means | Gate Criteria |
|---------|--------------|---------------|
| `v0.1.0-phase1-snapshot` | Baseline captured | git init + first commit |
| `v0.1.0` | Clean repo, governance in place | All Phase 0 tasks complete |
| `v0.2.0` | Full refactor, tests, SQLite | Phase 1 complete, 70% coverage |
| `v0.3.0` | Multi-asset paper + Telegram | 5 assets paper trading, Telegram working |
| `v1.0.0` | Live trading on CoinDCX | All live trading gates passed |

---

## 5. Rollback Strategy

### Tier 1: Single-File Recovery

Fastest rollback — recover one file from any tag without changing branch state.

```bash
# Recover a specific file from a tagged snapshot
git show v0.1.0-phase1-snapshot:data_fetch.py > recovered_data_fetch.py

# Restore a file directly into working tree
git checkout v0.1.0-phase1-snapshot -- indicators.py
```

**Use when:** A specific file was deleted or changed incorrectly.  
**Time to recover:** < 1 minute.

---

### Tier 2: Branch Rollback

Roll back an entire feature branch without touching `main` or `develop`.

```bash
# If branch changes caused a problem, simply don't merge
git checkout develop
# The branch can be deleted or retried from scratch
git branch -D cleanup/phase0-file-removal
```

**Use when:** A branch was found to break tests or behavior before merging.  
**Time to recover:** < 2 minutes.

---

### Tier 3: Develop Reset

Roll back `develop` to a known good commit.

```bash
# Find the last good commit
git log develop --oneline

# Reset develop (requires team coordination)
git checkout develop
git reset --hard <commit-hash>
git push origin develop --force-with-lease
```

**Use when:** A bad merge made it into `develop` and needs to be undone.  
**Coordination required:** Yes — notify team before force push.  
**Time to recover:** 5–15 minutes.

---

### Tier 4: Production Rollback (Main)

Roll back `main` to a previous release tag.

```bash
# Option A: Revert commit (safest — creates new commit)
git checkout main
git revert HEAD -m "revert: roll back vX.Y.Z due to [reason]"
git push origin main
git tag -a vX.Y.Z-rollback -m "rollback: reverting to pre-vX.Y.Z state"

# Option B: Hard reset to tag (destructive — requires team agreement)
git checkout main
git reset --hard vX.Y.Z-pre-release-snapshot
git push origin main --force-with-lease
```

**Use when:** A released version has a critical bug affecting live trading.  
**Coordination required:** Full team agreement. Document the incident.  
**Time to recover:** 15–30 minutes.

---

### Tier 5: Emergency — No Git

If git was not initialized before changes were made (should never happen after Phase 0):

1. Check Finder Trash (`~/.Trash/`) — deleted files are recoverable immediately
2. Check macOS Time Machine if enabled
3. Contact team — someone else may have a copy of the pre-change state

**Prevention:** This tier should never be needed after `v0.1.0-phase1-snapshot` is created.

---

## 6. Governance Summary Card

```
┌─────────────────────────────────────────────────────────────────┐
│                   AlgoEdge Governance Summary                   │
├─────────────────────────────────────────────────────────────────┤
│ BRANCHING    GitHub Flow + develop integration branch           │
│ COMMITS      Conventional Commits v1.0.0                        │
│ VERSIONING   Semantic Versioning (MAJOR.MINOR.PATCH)            │
│ PR MERGES    Squash → develop | Merge commit → main             │
│ PR REVIEWS   1 reviewer standard | 2 for risk/execution         │
│ RELEASES     release/vX.Y.Z branch → tag → merge               │
│ ROLLBACK     Tier 1 file | Tier 2 branch | Tier 3 develop       │
│                           | Tier 4 production | Tier 5 emergency │
│ SAFETY       No Friday merges | No self-merge | No live commits  │
│ SECRETS      .env only | Never in code | Never in commits        │
└─────────────────────────────────────────────────────────────────┘
```

---

*Last updated: 2026-06-04*
