"""CLI entrypoint for equity-research-signal-kit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from equity_kit.signals import rank_watchlist, run_walkforward_backtest, verify_research_claims


def main() -> int:
    parser = argparse.ArgumentParser(description="Score equity watchlists, run backtests, and audit primary citations.")
    parser.add_argument("--input", default="examples/sample_watchlist.json")
    parser.add_argument("--grid", default="config/equity_grid.json")
    args = parser.parse_args()

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    ranked = rank_watchlist(payload.get("watchlist", []), grid)
    backtests = {
        row["ticker"]: run_walkforward_backtest(row.get("daily_returns", []), grid)
        for row in payload.get("watchlist", [])
    }
    claim_audit = verify_research_claims(payload.get("claims", []), grid)
    print(json.dumps({"ranked_watchlist": ranked, "backtests": backtests, "claim_audit": claim_audit}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
