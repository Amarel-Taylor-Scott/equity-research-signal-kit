# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)) for educational, physical-systems, and quantitative research workflows. No third-party source code, proprietary market-data feeds, or personal portfolio records are copied or vendored into `src/`, `equity_kit/`, `config/`, or `examples/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Resource Efficiency Rebound (Jevons Paradox) | W. S. Jevons (1865); L. A. Greening, D. L. Greene, C. Difiglio (2000) | *The Coal Question*; *Energy efficiency and consumption: the rebound effect* (*Energy Policy*) | Grid-parameterized `efficiency_gain_x` vs `task_volume_elasticity` propagation across 10 manufacturing tiers in `src/physical_ai_rebound/engine.py`. |
| Market Concentration Index (HHI) | A. O. Hirschman (1945); O. C. Herfindahl (1950) | Concentration index in industrial organization | Normalized `supplier_hhi` contribution to `BOTTLENECK_PRESSURE` in `src/physical_ai_rebound/engine.py`. |
| Risk-Adjusted Return & Sharpe Ratio | W. F. Sharpe (1966, 1994) | *Mutual Fund Performance*; *The Sharpe Ratio* (*Journal of Portfolio Management*) | Volatility-scaled return proxy (`sharpe_proxy`) and annualized net-of-slippage `sharpe` in `equity_kit/signals.py`. |
| Cross-Sectional Momentum Factor | N. Jegadeesh, S. Titman (1993) | *Returns to Buying Winners and Selling Losers* (*Journal of Finance*) | Trailing 6-month risk-adjusted `momentum` normalization in `score_security()`. |
| Insider Transaction Imbalance & Peer Multiples | H. N. Seyhun (1986, 1998); B. Graham, D. L. Dodd (1934) | *Investment Intelligence from Insider Trading*; *Security Analysis* | Open-market net-buy ratio (`insider_imbalance`) and peer-median EV/EBITDA ratio (`valuation_discipline`) in `score_security()`. |
| Walk-Forward Evaluation & Maximum Drawdown | R. Pardo (1992, 2008); M. Magdon-Ismail, A. F. Atiya (2004) | *The Evaluation and Optimization of Trading Strategies*; maximum drawdown risk analysis | Sequential zero-lookahead equity curve, basis-point slippage deduction, and `max_drawdown_pct` in `run_walkforward_backtest()`. |
| Primary Filing Provenance Gate | U.S. SEC EDGAR public filing conventions | Form 10-K / 10-Q / 8-K / IR primary citation standards | Fail-closed required-field and URL-prefix verifier in `verify_research_claims()`. |

Please report any missing attribution or license notice issue via the repository issue tracker.
