# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)) for educational and analytical engineering workflows. No third-party source code or proprietary market-data feeds are copied or vendored into `equity_kit/`, `config/`, or `examples/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Risk-Adjusted Return & Sharpe Ratio | W. F. Sharpe (1966, 1994) | *Mutual Fund Performance*; *The Sharpe Ratio* (*Journal of Portfolio Management*) | Volatility-scaled return proxy (`sharpe_proxy`) and annualized net-of-slippage `sharpe` in `equity_kit/signals.py`. |
| Cross-Sectional Momentum Factor | N. Jegadeesh, S. Titman (1993) | *Returns to Buying Winners and Selling Losers* (*Journal of Finance*) | Trailing 6-month risk-adjusted `momentum` normalization in `score_security()`. |
| Insider Transaction Imbalance & Peer Multiples | H. N. Seyhun (1986, 1998); B. Graham, D. L. Dodd (1934) | *Investment Intelligence from Insider Trading*; *Security Analysis* | Open-market net-buy ratio (`insider_imbalance`) and peer-median EV/EBITDA ratio (`valuation_discipline`) in `score_security()`. |
| Walk-Forward Evaluation & Maximum Drawdown | R. Pardo (1992, 2008); M. Magdon-Ismail, A. F. Atiya (2004) | *The Evaluation and Optimization of Trading Strategies*; maximum drawdown risk analysis | Sequential zero-lookahead equity curve, basis-point slippage deduction, and `max_drawdown_pct` in `run_walkforward_backtest()`. |
| Primary Filing Provenance Gate | U.S. SEC EDGAR public filing conventions | Form 10-K / 10-Q / 8-K / IR primary citation standards | Fail-closed required-field and URL-prefix verifier in `verify_research_claims()`. |

Please report any missing attribution or license notice issue via the repository issue tracker.
