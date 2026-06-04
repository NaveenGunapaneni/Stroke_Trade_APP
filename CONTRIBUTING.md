# Contributing to AlgoEdge

Thank you for contributing. This document defines the standards all contributors must follow to maintain code quality, traceability, and safety in a financial system.

---

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Branch Strategy](#branch-strategy)
4. [Commit Standards](#commit-standards)
5. [Pull Request Standards](#pull-request-standards)
6. [Code Standards](#code-standards)
7. [Testing Requirements](#testing-requirements)
8. [Documentation Requirements](#documentation-requirements)
9. [Financial System Safety Rules](#financial-system-safety-rules)

---

## Code of Conduct

- Be direct and constructive in code review.
- Never merge unreviewed changes to `main`.
- Never commit secrets, API keys, or credentials.
- Any change that touches risk, execution, or position sizing requires a second reviewer.

---

## Getting Started

```bash
# 1. Clone the repository
git clone <repo-url>
cd algoedge

# 2. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install production and dev dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 4. Copy environment template
cp .env.example .env
# Edit .env and fill in your values

# 5. Verify installation
python3 -m pytest tests/ --co -q
python3 backtest.py
```

---

## Branch Strategy

We follow **GitHub Flow** — a simplified trunk-based model appropriate for a small team with continuous deployment.

### Branch Types

| Branch | Purpose | Who Creates | Merges Into |
|--------|---------|-------------|-------------|
| `main` | Production-ready, protected | — | — |
| `develop` | Integration branch for ongoing work | Lead developer | `main` via release |
| `feature/<ticket>-<slug>` | New capability | Any contributor | `develop` |
| `fix/<ticket>-<slug>` | Bug fix | Any contributor | `develop` or `main` (hotfix) |
| `cleanup/<slug>` | Refactoring, file removal | Any contributor | `develop` |
| `release/v<X.Y.Z>` | Release preparation | Lead developer | `main` + tag |
| `hotfix/v<X.Y.Z>-<slug>` | Critical production fix | Lead developer | `main` + `develop` |
| `chore/<slug>` | Config, docs, tooling | Any contributor | `develop` |

### Branch Rules

- `main` is **protected** — no direct commits, no force push
- All work starts from the latest `develop`
- Branch names are lowercase, hyphen-separated
- Include ticket/issue number when applicable: `feature/23-coindcx-provider`
- Delete branches after merging

### Examples

```bash
# Start a new feature
git checkout develop
git pull origin develop
git checkout -b feature/42-telegram-notifier

# Start a bug fix
git checkout develop
git checkout -b fix/11-update-balance-not-called

# Start cleanup
git checkout develop
git checkout -b cleanup/phase0-file-removal
```

---

## Commit Standards

We use **Conventional Commits** (https://www.conventionalcommits.org/).

### Format

```
<type>(<scope>): <short summary>

[optional body]

[optional footer(s)]
```

### Types

| Type | When to Use |
|------|-------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `refactor` | Code restructuring with no behavior change |
| `test` | Adding or updating tests |
| `docs` | Documentation only |
| `chore` | Build system, tooling, config, dependencies |
| `cleanup` | File removal, dead code removal |
| `perf` | Performance improvement |
| `style` | Formatting, whitespace (no logic change) |
| `ci` | CI/CD configuration |

### Scope (optional but encouraged)

Use the module or layer name: `data`, `risk`, `strategy`, `execution`, `notifications`, `risk_guard`, `backtest`, `config`

### Rules

- Summary line: max 72 characters, present tense, no period at end
- Body: explain **why**, not what (the diff shows what)
- Reference issues: `Closes #42`, `Fixes TD-11`
- Breaking changes: add `BREAKING CHANGE:` in footer

### Examples

```
feat(notifications): implement TelegramNotifier with signal cards

Implements the TelegramNotifier class against the Notifier ABC.
Sends formatted signal messages including direction, entry, SL, TP,
confluence score, and risk/reward ratio.

Closes #15
```

```
fix(risk): wire update_balance() call in trading cycle

RiskManager.update_balance() was never called in TradingSystem.run_once(),
causing peak_balance to remain 0.0 and drawdown protection to be
permanently inactive.

Fixes TD-11
```

```
chore: initialize git repository and add .gitignore

Phase 1A repository safety setup. Establishes pre-cleanup baseline
snapshot at v0.1.0-phase1-snapshot.
```

---

## Pull Request Standards

### PR Title

Follow the same Conventional Commits format as commit messages.

### PR Description Template

```markdown
## Summary
[2–4 sentences describing what changed and why]

## Changes
- [Module/file]: [what changed]
- [Module/file]: [what changed]

## Testing Done
- [ ] Unit tests added/updated
- [ ] Existing tests pass (`pytest tests/`)
- [ ] Manual test: [describe what you ran]

## Technical Debt
- Resolves: TD-XX
- Introduces: [none | description]

## Risk Assessment
- [ ] No risk management logic changed
- [ ] No execution logic changed
- [ ] No config defaults changed
- OR: [describe what risk-sensitive code changed and how it was reviewed]

## Checklist
- [ ] Code follows project style (black, ruff)
- [ ] No secrets or API keys in code
- [ ] Documentation updated if behavior changed
- [ ] CHANGELOG.md updated
```

### PR Rules

- Minimum 1 reviewer for all PRs
- Minimum 2 reviewers for: risk layer, execution layer, position sizing
- All CI checks must pass before merge
- Squash merge into `develop` for feature branches
- Merge commit into `main` for release branches (preserve history)
- No PR merges on Fridays (financial system safety rule)

---

## Code Standards

### Style

- **Formatter:** `black` with `line-length = 100`
- **Linter:** `ruff`
- **Type checker:** `mypy`
- Run before every commit: `black . && ruff check . && mypy src/`

### Python Standards

- Python 3.10+ features allowed
- All public functions and classes must have docstrings
- All function parameters and return types must have type annotations
- Use `logging` module — never `print()` in production code
- Use `pathlib.Path` — never `os.path` string concatenation
- Secrets always from environment variables — never hardcoded

### File Organization

- One class per file for major classes (`Strategy`, `Broker`, `DataSource`)
- `__init__.py` only re-exports public API — no logic
- Tests mirror the source structure: `src/risk/position_sizing.py` → `tests/unit/test_position_sizing.py`

---

## Testing Requirements

### Coverage Targets

| Phase | Minimum Coverage |
|-------|----------------|
| Phase 1 | 60% |
| Phase 2 | 70% |
| Phase 3+ | 80% |

### Test Types Required

- **Unit tests:** Required for all functions in `src/indicators/`, `src/risk/`, `src/strategy/`
- **Integration tests:** Required for `BacktestEngine`, `WalkForwardEvaluator`, `Portfolio`
- **No live API tests in CI:** Use `@pytest.mark.live` and skip by default

### Running Tests

```bash
# All tests
pytest tests/

# With coverage
pytest tests/ --cov=src --cov-report=term-missing

# Unit only
pytest tests/unit/

# Skip live API tests
pytest tests/ -m "not live"
```

---

## Documentation Requirements

- Any new module must have a module-level docstring
- Any new public function must have a Google-style docstring
- Any behavior change must update the relevant `docs/` file
- Breaking changes must be logged in `CHANGELOG.md` before merging

---

## Financial System Safety Rules

These rules exist because bugs in a trading system can cause real financial loss.

1. **Never commit directly to `main`** — even the lead developer
2. **No merges on Fridays or before market open** — if something breaks, you want time to fix it
3. **Risk/execution changes require 2 reviewers**
4. **Any change to position sizing or SL/TP calculation requires a backtest run** — results must be attached to the PR
5. **All new order types must pass paper trading for 48 hours** before live deployment
6. **The kill switch must be tested** before enabling live trading on any new asset
7. **Secrets must never appear in logs, error messages, or PR descriptions**

---

*Last updated: 2026-06-04*
