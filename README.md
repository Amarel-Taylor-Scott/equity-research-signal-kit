# equity-research-signal-kit

Stdlib-only, grid-driven multi-factor equity research toolkit: continuous `0-100` composite factor scoring (risk-adjusted momentum, insider buy/sell imbalance, supply-chain bottleneck moat, peer-relative EV/EBITDA valuation discipline, and volatility stability), zero-lookahead walk-forward backtesting, and fail-closed primary-filing claim verification.

> Disclaimer: Research and engineering toolkit for educational and analytical workflows only. Not financial or investment advice.

## Features

- **Continuous `0-100` Grid-Driven Factor Scoring (`config/equity_grid.json`):** Transparent weights across `momentum`, `insider_imbalance`, `bottleneck_moat`, `valuation_discipline`, and `risk_stability` producing a `0.00 - 100.00` `composite_score` and disaggregated `[0.0, 1.0]` factor vector.
- **Walk-Forward Backtest Evaluator:** Computes slippage-adjusted total return, max drawdown, annualized Sharpe ratio, and win rate with zero external dependencies.
- **Fail-Closed Primary-Filing Citation Verifier:** Quarantines catalyst claims that lack a required ticker, claim text, filing date, or primary SEC/IR URL prefix (`PRIMARY_SOURCE_ATTACHED` vs structured `rejection_reasons`).

## Quickstart

```bash
python3 -m equity_kit.cli --input examples/sample_watchlist.json --grid config/equity_grid.json
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

`score_security()` emits a continuous `0.00 - 100.00` `composite_score` paired with all five normalized `[0.0, 1.0]` sub-factors so analysts can inspect cross-factor epistemic contention (for example, strong `momentum` and `bottleneck_moat` offset by weak `valuation_discipline` or heavy insider selling) while `verify_research_claims()` enforces a hard structural provenance gate on primary filing citations.

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Ecosystem, Live Browser Playgrounds & Hosted Org Brain

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Zero-Upload Browser Playgrounds:** [amarel-taylor-scott.github.io/playgrounds](https://amarel-taylor-scott.github.io/playgrounds/)
- **Free Zero-Login Policy Contradiction Shield:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Managed Multi-Workspace Analog `0-100` Org Brain:** [teleionlabs.com/pricing](https://teleionlabs.com/pricing)

## License

Licensed under the [MIT License](LICENSE).
