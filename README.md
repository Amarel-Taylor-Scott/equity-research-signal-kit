# equity-research-signal-kit

Stdlib-only, grid-driven multi-factor equity research toolkit: risk-adjusted momentum, insider buy/sell imbalance, supply-chain bottleneck scoring, zero-lookahead walk-forward backtesting, and fail-closed primary-filing claim verification.

> Disclaimer: Research and engineering toolkit for educational and analytical workflows only. Not financial or investment advice.

## Features
- **Grid-Driven Factor Scoring (`config/equity_grid.json`):** Transparent weights for momentum, insider flow imbalance, supply-chain bottleneck exposure, valuation discipline vs peer median, and volatility stability.
- **Walk-Forward Backtest Evaluator:** Computes slippage-adjusted total return, max drawdown, annualized Sharpe ratio, and win rate with zero external dependencies.
- **Fail-Closed Research Verification Queue:** Rejects catalyst claims that lack a primary SEC/IR filing URL and filing date.

## Quickstart
```bash
python3 -m equity_kit.cli --input examples/sample_watchlist.json --grid config/equity_grid.json
python3 -m unittest discover -s tests -v
```

---

## Ecosystem & Related Work

Built as part of the open tooling suite by **Taylor Amarel** / **Teleion Labs**:

- **Hosted Multi-Agent Org-Brain:** [teleionlabs.com](https://teleionlabs.com)
- **Public Benchmarks & Portfolio:** [benchmarks.teleionlabs.com/portfolio/](https://benchmarks.teleionlabs.com/portfolio/)
- **AI Prompting & Workflows Newsletter:** [luxeprompting.com](https://luxeprompting.com)
- **Company & Market Research Briefings:** [lotsofcompanies.com](https://lotsofcompanies.com)

Licensed under the [MIT License](LICENSE).
