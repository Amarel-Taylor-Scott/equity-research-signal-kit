---
name: equity-research-signal-kit
description: Pure-stdlib multi-factor equity research scorer (0-100 composite factor strength), slippage-adjusted walk-forward backtester, and fail-closed primary-filing citation verifier.
---

# equity-research-signal-kit

Use this skill to run deterministic, offline multi-factor watchlist scoring, slippage-adjusted walk-forward return/drawdown evaluation, and fail-closed primary-filing citation verification on structured JSON equity research inputs.

> Educational and analytical engineering toolkit only; not investment advice.

## Guarantees and Scope

- Pure Python 3.10+ standard library (`json`, `math`, `argparse`, `pathlib`): zero third-party dependencies, zero live market-data scraping, and zero network calls.
- Grid-parameterized (`config/equity_grid.json`): 5-factor weights, slippage basis points, annual trading days, risk-free rate, and required citation fields/URL prefixes are resolved from declarative JSON configuration.
- Dual analog + structural design: continuous `0-100` multi-factor signal scoring (`composite_score`) paired with a fail-closed primary-source provenance gate (`verify_research_claims()`).

## Deterministic CLI Workflow

```bash
# 1. Score watchlist factors, evaluate walk-forward backtests, and audit filing claims on sample data
python3 -m equity_kit.cli --input examples/sample_watchlist.json --grid config/equity_grid.json

# 2. Evaluate a custom research watchlist and catalyst-claim JSON payload
python3 -m equity_kit.cli --input /path/to/watchlist.json --grid config/equity_grid.json

# 3. Run the offline unit test suite
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

`score_security()` maps five orthogonal inputs into `[0.0, 1.0]` (`momentum`, `insider_imbalance`, `bottleneck_moat`, `valuation_discipline`, `risk_stability`) and combines them into `composite_score` (`0.00 - 100.00`):

| `0-100` `composite_score` Band | Cohort Label | Epistemic & Analytical Signal Reading |
| --- | --- | --- |
| `70.0 - 100.0` | `HIGH_CONVICTION` | High multi-factor alignment across risk-adjusted momentum, insider buying, moat, valuation, and stability |
| `50.0 - 69.99` | `WATCHLIST` | Mixed factor contention (e.g., strong moat/momentum tempered by elevated multiple or volatility) |
| `0.0 - 49.99` | `AVOID_OR_WAIT` | Weak composite signal strength or adverse insider/valuation divergence |

Always pair `composite_score` with `claim_audit`: any catalyst claim missing `ticker`, `claim`, `filing_date`, or an allowed primary `source_url` is quarantined in `claim_audit.rejected` regardless of factor score.

## Reference Files

- Overview and disclaimer: [README.md](README.md)
- Default factor/backtest/verification grid: [config/equity_grid.json](config/equity_grid.json)
- Synthetic watchlist fixture: [examples/sample_watchlist.json](examples/sample_watchlist.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
