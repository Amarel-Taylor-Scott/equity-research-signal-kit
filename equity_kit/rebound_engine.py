"""Bridge module exposing the Rule 01/02 Physical-AI supply-chain rebound engine under equity_kit."""
from __future__ import annotations

from pathlib import Path
import sys

_SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from physical_ai_rebound.engine import (  # noqa: E402
    PhysicalAiReboundGrid,
    ReboundGridGovernanceError,
    evaluate_entity_bottleneck_exposure,
    propagate_supply_chain_rebound,
)

__all__ = [
    "PhysicalAiReboundGrid",
    "ReboundGridGovernanceError",
    "evaluate_entity_bottleneck_exposure",
    "propagate_supply_chain_rebound",
]

from physical_ai_rebound.materials_bom import (  # noqa: E402
    MaterialsSupplyGrid,
    compute_herfindahl_index,
    evaluate_bom_echelon_bottlenecks,
    evaluate_substrate_materials,
)

__all__ = list(__all__) + [
    "MaterialsSupplyGrid",
    "compute_herfindahl_index",
    "evaluate_bom_echelon_bottlenecks",
    "evaluate_substrate_materials",
]
