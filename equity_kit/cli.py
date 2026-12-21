"""CLI entrypoint for equity-research-signal-kit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from equity_kit.rebound_engine import (
    MaterialsSupplyGrid,
    evaluate_bom_echelon_bottlenecks,
    PhysicalAiReboundGrid,
    evaluate_entity_bottleneck_exposure,
    propagate_supply_chain_rebound,
)
from equity_kit.signals import rank_watchlist, run_walkforward_backtest, verify_research_claims


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score equity watchlists, run backtests, audit primary citations, and propagate Physical-AI supply-chain rebound."
    )
    parser.add_argument("--input", default="examples/sample_watchlist.json")
    parser.add_argument("--grid", default="config/equity_grid.json")
    parser.add_argument("--rebound-grid", default="config/physical_ai_rebound_grid.json")
    parser.add_argument("--materials-grid", default=str(Path(__file__).resolve().parent.parent / "config" / "materials_supply_grid.json"))
    parser.add_argument("--regime", default=None)
    parser.add_argument("--efficiency-gain-x", type=float, default=None)
    parser.add_argument("--task-volume-elasticity", type=float, default=None)
    args = parser.parse_args(argv)

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    ranked = rank_watchlist(payload.get("watchlist", []), grid)
    backtests = {
        row["ticker"]: run_walkforward_backtest(row.get("daily_returns", []), grid)
        for row in payload.get("watchlist", [])
    }
    claim_audit = verify_research_claims(payload.get("claims", []), grid)

    rebound_overrides: dict[str, float] = {}
    if args.efficiency_gain_x is not None:
        rebound_overrides["efficiency_gain_x"] = args.efficiency_gain_x
    if args.task_volume_elasticity is not None:
        rebound_overrides["task_volume_elasticity"] = args.task_volume_elasticity

    rebound_node_grid = PhysicalAiReboundGrid.from_path(args.rebound_grid, regime_name=args.regime)
    rebound_report = propagate_supply_chain_rebound(rebound_node_grid, overrides=rebound_overrides)
    profiles = payload.get("supply_chain_profiles", [])
    if profiles:
        rebound_report["entity_exposures"] = evaluate_entity_bottleneck_exposure(
            profiles,
            rebound_report,
            rebound_node_grid,
        )

    indent_digits = int(grid["scoring"]["round_digits_score"])
    print(
        json.dumps(
            {
                "ranked_watchlist": ranked,
                "backtests": backtests,
                "claim_audit": claim_audit,
                "physical_ai_rebound": rebound_report,
                "materials_and_fab_bom": evaluate_bom_echelon_bottlenecks(MaterialsSupplyGrid.from_path(Path(args.materials_grid))),
            },
            indent=indent_digits,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
