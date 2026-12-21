"""Multi-factor equity research scorer, walk-forward backtester, and Physical-AI rebound kit."""
from __future__ import annotations

from equity_kit.rebound_engine import (
    MaterialsSupplyGrid,
    compute_herfindahl_index,
    evaluate_bom_echelon_bottlenecks,
    evaluate_substrate_materials,
    PhysicalAiReboundGrid,
    ReboundGridGovernanceError,
    evaluate_entity_bottleneck_exposure,
    propagate_supply_chain_rebound,
)
from equity_kit.signals import (
    clamp_unit,
    rank_watchlist,
    run_walkforward_backtest,
    score_security,
    verify_research_claims,
)

__all__ = [
    "MaterialsSupplyGrid",
    "compute_herfindahl_index",
    "evaluate_bom_echelon_bottlenecks",
    "evaluate_substrate_materials",
    "PhysicalAiReboundGrid",
    "ReboundGridGovernanceError",
    "clamp_unit",
    "evaluate_entity_bottleneck_exposure",
    "propagate_supply_chain_rebound",
    "rank_watchlist",
    "run_walkforward_backtest",
    "score_security",
    "verify_research_claims",
]
