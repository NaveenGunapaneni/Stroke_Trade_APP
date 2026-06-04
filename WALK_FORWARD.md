# Walk-Forward Validation

The walk-forward engine tests whether the strategy remains stable as time moves
forward. It does not optimize parameters and does not curve-fit. It measures
train windows, judges test windows, and reports conservative failure reasons.

## Folder Structure

```text
validation/
  __init__.py
  walk_forward/
    __init__.py
    splitter.py
    evaluator.py
    regime_analysis.py
    stability.py
    reporting.py
```

## Run

The default command is sized for the currently available 60-day intraday cache:

```bash
python walk_forward.py
```

For deeper research with a larger historical dataset:

```bash
python walk_forward.py --train-days 180 --test-days 30 --step-days 30
```

## Reports

```text
logs/walk_forward/WALK_FORWARD_REPORT.csv
logs/walk_forward/WALK_FORWARD_REGIME_REPORT.csv
logs/walk_forward/WALK_FORWARD_EQUITY.csv
logs/walk_forward/SYSTEM_EVALUATION.csv
```

## Current Evaluation

Latest run used:

```text
train_days = 30
test_days  = 10
step_days  = 10
windows    = 4
```

Current status:

```text
SYSTEM STATUS: Requires more samples
OVERFIT RISK:  high
CONSISTENCY:   37.94
```

Why:

- Test windows had positive expectancy.
- Test windows had too few trades to trust statistically.
- In-sample profit factor materially exceeded out-of-sample profit factor.

Professional interpretation:

The strategy remains research-only until it produces enough out-of-sample trades
across multiple rolling windows. Positive returns are not enough. Stability and
sample size must also pass.
