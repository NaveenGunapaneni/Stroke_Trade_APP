# Changelog

All notable changes to AlgoEdge are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).  
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## Versioning Guide

```
MAJOR.MINOR.PATCH[-LABEL]

MAJOR — Breaking change to public API or trading behavior
MINOR — New capability added (new asset, new strategy, new execution mode)
PATCH — Bug fix, documentation update, dependency update

Labels:
  -alpha.N   — Internal development, not for paper/live use
  -beta.N    — Feature complete, testing in progress
  -rc.N      — Release candidate, final testing
  (no label) — Production release
```

### Version Milestones

| Version | Milestone | Status |
|---------|-----------|--------|
| `0.1.0-phase1-snapshot` | Pre-cleanup baseline | Planned |
| `0.1.0` | Phase 0 cleanup complete | Planned |
| `0.2.0` | Phase 1 foundation refactor complete | Planned |
| `0.3.0-beta.1` | Phase 2 multi-asset + Telegram beta | Planned |
| `0.3.0` | Phase 2 complete — multi-asset paper trading | Planned |
| `1.0.0-rc.1` | Phase 3 live trading release candidate | Planned |
| `1.0.0` | Phase 3 complete — live trading on CoinDCX | Planned |

---

## [Unreleased]

### Planned for `0.1.0`
- Repository safety: git initialization, .gitignore, .env.example
- Documentation: CONTRIBUTING.md, CHANGELOG.md, RELEASE_PROCESS.md, DEVELOPMENT_WORKFLOW.md
- Project governance documents
- Cleanup: remove 11 redundant files, migrate 4 files to docs/
- Infrastructure: pinned requirements.txt, requirements-dev.txt, pyproject.toml
- Bug fixes: TD-11 (update_balance), TD-06 (get_equity)

---

## [0.1.0-phase1-snapshot] — PENDING

> This tag will be created immediately before any cleanup operations.
> It represents the complete Phase 1 system as-delivered, before transformation begins.
> **This is the rollback point.**

### Summary
- First git commit — full Phase 1 XAUUSD semi-automated trading system
- 44 Python files, ~4,000 lines of code
- Functional modules: data, indicators, strategy, risk, risk_guard, execution, notifications, trade_logging, backtesting, validation
- Walk-forward validation with regime attribution
- Paper trading with CLI human-in-the-loop approval
- Single asset: XAUUSD via Yahoo Finance

---

<!-- 
TEMPLATE FOR FUTURE ENTRIES — copy this block for each release

## [X.Y.Z] — YYYY-MM-DD

### Added
- 

### Changed
- 

### Fixed
- 

### Removed
- 

### Security
- 

### Technical Debt Resolved
- TD-XX: description

### Migration Notes
> Any breaking changes or manual steps required when upgrading

-->
