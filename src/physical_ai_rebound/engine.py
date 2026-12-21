"""Pure-stdlib Jevons-paradox Physical-AI supply-chain rebound and bottleneck engine."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any


class ReboundGridGovernanceError(ValueError):
    """Raised when a Physical-AI rebound configuration grid violates governance invariants."""


def clamp_unit(value: float) -> float:
    """Clamp a floating-point scalar into the closed unit interval [0.0, 1.0]."""
    return max(0.0, min(1.0, float(value)))


def clamp_bounds(value: float, low: float, high: float) -> float:
    """Clamp a numeric scalar between explicit parameter bounds."""
    return max(float(low), min(float(high), float(value)))


class PhysicalAiReboundGrid:
    """Multi-dimensional NodeGrid with lifecycle verification and boundary auto-expansion."""

    def __init__(self, spec: dict[str, Any], regime_name: str | None = None) -> None:
        self.spec = copy.deepcopy(spec)
        self.regime_name = regime_name or str(self.spec["active_regime"])
        self._validate_governance()

    @classmethod
    def from_path(
        cls,
        grid_path: str | Path = "config/physical_ai_rebound_grid.json",
        regime_name: str | None = None,
    ) -> "PhysicalAiReboundGrid":
        payload = json.loads(Path(grid_path).read_text(encoding="utf-8"))
        return cls(payload, regime_name=regime_name)

    def _validate_governance(self) -> None:
        regimes = self.spec.get("regimes", {})
        if self.regime_name not in regimes:
            raise ReboundGridGovernanceError(f"Unknown regime: {self.regime_name}")
        cell = regimes[self.regime_name]
        expected_order = list(self.spec.get("lifecycle_order", []))
        if not expected_order:
            raise ReboundGridGovernanceError("Missing lifecycle_order in rebound grid")
        promoted_stage = expected_order[-1]
        if cell.get("stage") != promoted_stage:
            raise ReboundGridGovernanceError(
                f"Regime {self.regime_name} is not promoted: stage={cell.get('stage')}"
            )
        if list(cell.get("history", [])) != expected_order:
            raise ReboundGridGovernanceError(
                f"Regime {self.regime_name} lifecycle history does not match canonical order"
            )
        if float(cell["efficiency_gain_x"]) < 1.0:
            raise ReboundGridGovernanceError("efficiency_gain_x must be >= 1.0")
        tiers = list(self.spec.get("tiers", []))
        if not tiers:
            raise ReboundGridGovernanceError("Grid must declare physical supply-chain tiers")

    @property
    def active_cell(self) -> dict[str, Any]:
        return dict(self.spec["regimes"][self.regime_name])

    def resolve_parameters(
        self,
        overrides: dict[str, float] | None = None,
        auto_expand: bool = True,
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        """Resolve clamped or boundary-auto-expanded regime parameters."""
        cell = dict(self.active_cell)
        bounds = self.spec["parameter_bounds"]
        expansions: list[dict[str, Any]] = []
        raw_overrides = overrides or {}

        for axis_name, bound in bounds.items():
            raw_val = float(raw_overrides.get(axis_name, cell[axis_name]))
            low = float(bound["low"])
            high = float(bound["high"])
            expand_mult = float(bound.get("auto_expand_multiplier", 1.0))

            if auto_expand and raw_val > high and expand_mult > 1.0:
                new_high = high
                while raw_val > new_high:
                    new_high = new_high * expand_mult
                bound["high"] = new_high
                self.spec["generation"] = int(self.spec.get("generation", 1)) + 1
                expansions.append(
                    {
                        "axis": axis_name,
                        "previous_high": high,
                        "expanded_high": new_high,
                        "new_generation": self.spec["generation"],
                    }
                )
                high = new_high

            cell[axis_name] = clamp_bounds(raw_val, low, high)

        return cell, expansions


def _compute_jevons_multipliers(cell: dict[str, Any], scaling: dict[str, Any]) -> dict[str, Any]:
    efficiency_gain = float(cell["efficiency_gain_x"])
    elasticity = float(cell["task_volume_elasticity"])
    compression_exp = float(cell.get("unit_token_compression_exponent", 1.0))
    mult_digits = int(scaling["multiplier_round_digits"])

    unit_resource_per_task = 1.0 / (efficiency_gain ** compression_exp)
    task_volume_multiplier = efficiency_gain ** elasticity
    net_compute_demand_multiplier = task_volume_multiplier * unit_resource_per_task
    is_jevons_rebound = net_compute_demand_multiplier > 1.0

    return {
        "efficiency_gain_x": round(efficiency_gain, mult_digits),
        "task_volume_elasticity": round(elasticity, mult_digits),
        "unit_resource_per_task": round(unit_resource_per_task, mult_digits),
        "task_volume_multiplier": round(task_volume_multiplier, mult_digits),
        "net_compute_demand_multiplier": round(net_compute_demand_multiplier, mult_digits),
        "jevons_rebound_active": is_jevons_rebound,
    }


def _score_single_tier(
    tier: dict[str, Any],
    cell: dict[str, Any],
    jevons: dict[str, Any],
    scaling: dict[str, Any],
    weights: dict[str, Any],
) -> dict[str, Any]:
    scale_max = float(scaling["score_scale_max"])
    digits = int(scaling["round_digits"])
    mult_digits = int(scaling["multiplier_round_digits"])

    net_mult = float(jevons["net_compute_demand_multiplier"])
    beta = clamp_unit(float(tier["rebound_coupling_beta"]))
    physical_floor = clamp_unit(float(tier["physical_floor_share"]))
    tariff_sens = clamp_unit(float(tier["tariff_reshoring_sensitivity"]))
    tariff_shock = clamp_unit(float(cell["tariff_shock_intensity"]))

    # Physical demand combines irreducible physical floor with rebound-coupled growth
    rebound_delta = net_mult - 1.0
    if rebound_delta >= 0.0:
        tier_demand_mult = 1.0 + (beta * rebound_delta) + (tariff_sens * tariff_shock * physical_floor)
    else:
        compression_drag = (1.0 - physical_floor) * beta * abs(rebound_delta)
        reshoring_offset = tariff_sens * tariff_shock * physical_floor
        tier_demand_mult = max(physical_floor, 1.0 - compression_drag + reshoring_offset)

    # Bottleneck pressure sub-signals in [0, 1]
    base_util = clamp_unit(float(tier["baseline_utilization"]))
    effective_util = clamp_unit(base_util * (tier_demand_mult / max(1.0, tier_demand_mult * base_util)))
    # Non-linear knee utilization pressure
    knee = float(scaling["utilization_critical_knee"])
    knee_span = float(scaling["utilization_knee_span"])
    raw_pushed_util = clamp_unit(base_util + ((tier_demand_mult - 1.0) * knee_span))
    util_norm = clamp_unit((raw_pushed_util - (1.0 - knee)) / knee) if knee > 0.0 else raw_pushed_util

    lead_norm = clamp_unit(float(tier["lead_time_months"]) / float(scaling["reference_lead_time_months"]))
    hhi_norm = clamp_unit(float(tier["supplier_hhi"]) / float(scaling["hhi_max"]))
    qual_norm = clamp_unit(
        float(tier["qualification_months"]) / float(scaling["reference_qualification_months"])
    )

    bp_w = weights["bottleneck_pressure"]
    pressure_unit = clamp_unit(
        util_norm * float(bp_w["utilization_saturation"])
        + lead_norm * float(bp_w["lead_time_stretch"])
        + hhi_norm * float(bp_w["concentration_hhi"])
        + qual_norm * float(bp_w["qualification_barrier"])
    )
    bottleneck_pressure = round(pressure_unit * scale_max, digits)

    # Heat score in [0, 100]
    torque_sat = float(scaling["demand_torque_saturation"])
    torque_norm = clamp_unit(tier_demand_mult / torque_sat) if torque_sat > 0.0 else 0.0
    backlog_norm = clamp_unit(float(tier["backlog_momentum"]))
    heat_w = weights["heat"]
    heat_unit = clamp_unit(
        torque_norm * float(heat_w["rebound_demand_torque"])
        + pressure_unit * float(heat_w["bottleneck_pressure_link"])
        + backlog_norm * float(heat_w["backlog_momentum"])
    )
    heat_score = round(heat_unit * scale_max, digits)

    # Confidence score in [0, 100] with default 70% usable confidence floor
    conf_w = weights["confidence"]
    filing_cov = clamp_unit(float(tier["primary_filing_coverage"]))
    backlog_clarity = clamp_unit(float(tier["backlog_disclosure_clarity"]))
    freshness = clamp_unit(float(tier["capacity_telemetry_freshness"]))
    confidence_unit = clamp_unit(
        filing_cov * float(conf_w["primary_filing_coverage"])
        + backlog_clarity * float(conf_w["backlog_disclosure_clarity"])
        + freshness * float(conf_w["capacity_telemetry_freshness"])
    )
    usable_confidence_pct = round(confidence_unit * scale_max, digits)
    confidence_floor = float(cell["usable_confidence_floor_pct"])

    # Strategy durability score in [0, 100]
    strat_w = weights["strategy"]
    domestic_insulation = clamp_unit(
        (tariff_sens * float(scaling["neutral_unit"])) + (qual_norm * float(scaling["neutral_unit"]))
    )
    strategy_unit = clamp_unit(
        qual_norm * float(strat_w["qualification_moat"])
        + physical_floor * float(strat_w["physical_irreducibility"])
        + domestic_insulation * float(strat_w["domestic_reshoring_insulation"])
        + confidence_unit * float(strat_w["primary_evidence_quality"])
    )
    strategy_score = round(strategy_unit * scale_max, digits)

    high_floor = float(scaling["high_pressure_band_floor"])
    mod_floor = float(scaling["moderate_pressure_band_floor"])
    if bottleneck_pressure >= high_floor:
        pressure_band = "ACUTE_PHYSICAL_CHOKEPOINT"
    elif bottleneck_pressure >= mod_floor:
        pressure_band = "TIGHTENING_CAPACITY"
    else:
        pressure_band = "ELASTIC_SUPPLY"

    return {
        "tier_id": str(tier["tier_id"]),
        "tier_order": int(tier["tier_order"]),
        "display_name": str(tier["display_name"]),
        "tier_demand_multiplier": round(tier_demand_mult, mult_digits),
        "effective_utilization": round(max(effective_util, raw_pushed_util), mult_digits),
        "scores": {
            "HEAT": heat_score,
            "STRATEGY": strategy_score,
            "BOTTLENECK_PRESSURE": bottleneck_pressure,
        },
        "usable_confidence_pct": usable_confidence_pct,
        "usable_confidence_floor_pct": round(confidence_floor, digits),
        "meets_usable_confidence_floor": usable_confidence_pct >= confidence_floor,
        "pressure_band": pressure_band,
    }


def propagate_supply_chain_rebound(
    grid: PhysicalAiReboundGrid | dict[str, Any],
    regime_name: str | None = None,
    overrides: dict[str, float] | None = None,
    auto_expand: bool = True,
) -> dict[str, Any]:
    """Propagate Jevons token-compression rebound across all configured physical tiers."""
    node_grid = (
        grid
        if isinstance(grid, PhysicalAiReboundGrid)
        else PhysicalAiReboundGrid(grid, regime_name=regime_name)
    )
    if regime_name and node_grid.regime_name != regime_name:
        node_grid = PhysicalAiReboundGrid(node_grid.spec, regime_name=regime_name)

    cell, expansions = node_grid.resolve_parameters(overrides=overrides, auto_expand=auto_expand)
    scaling = node_grid.spec["analog_scaling"]
    weights = node_grid.spec["score_weights"]
    jevons = _compute_jevons_multipliers(cell, scaling)

    tier_reports = [
        _score_single_tier(tier, cell, jevons, scaling, weights)
        for tier in node_grid.spec["tiers"]
    ]
    tier_reports.sort(
        key=lambda item: (
            item["scores"]["BOTTLENECK_PRESSURE"],
            item["scores"]["STRATEGY"],
            item["scores"]["HEAT"],
        ),
        reverse=True,
    )

    usable_tiers = [t for t in tier_reports if t["meets_usable_confidence_floor"]]
    return {
        "schema_id": str(node_grid.spec["schema_id"]),
        "grid_id": str(node_grid.spec["grid_id"]),
        "generation": int(node_grid.spec["generation"]),
        "regime": node_grid.regime_name,
        "boundary_expansions": expansions,
        "jevons_rebound_kinematics": jevons,
        "tier_count": len(tier_reports),
        "usable_tier_count": len(usable_tiers),
        "tiers": tier_reports,
    }


def evaluate_entity_bottleneck_exposure(
    entities: list[dict[str, Any]],
    rebound_report: dict[str, Any],
    grid: PhysicalAiReboundGrid | dict[str, Any],
) -> list[dict[str, Any]]:
    """Map research entities onto physical supply-chain tiers with 0-100 analog scores."""
    node_grid = grid if isinstance(grid, PhysicalAiReboundGrid) else PhysicalAiReboundGrid(grid)
    scaling = node_grid.spec["analog_scaling"]
    scale_max = float(scaling["score_scale_max"])
    digits = int(scaling["round_digits"])
    neutral = float(scaling["neutral_unit"])
    confidence_floor = float(node_grid.active_cell["usable_confidence_floor_pct"])

    tier_index = {t["tier_id"]: t for t in rebound_report["tiers"]}
    results: list[dict[str, Any]] = []

    for entity in entities:
        tier_weights_raw = dict(entity.get("tier_exposures", {}))
        valid_items = [
            (tid, max(0.0, float(w)))
            for tid, w in tier_weights_raw.items()
            if tid in tier_index and float(w) > 0.0
        ]
        total_w = sum(w for _, w in valid_items)
        evidence_completeness = clamp_unit(float(entity.get("evidence_completeness", neutral)))
        qualification_moat = clamp_unit(float(entity.get("qualification_moat", neutral)))
        balance_sheet_resilience = clamp_unit(float(entity.get("balance_sheet_resilience", neutral)))

        if total_w <= 0.0:
            results.append(
                {
                    "entity_id": str(entity.get("entity_id", entity.get("ticker", "UNKNOWN"))),
                    "primary_tier": "unmapped",
                    "scores": {"HEAT": 0.0, "STRATEGY": 0.0, "BOTTLENECK_PRESSURE": 0.0},
                    "usable_confidence_pct": round(evidence_completeness * scale_max, digits),
                    "meets_usable_confidence_floor": False,
                    "research_disposition": "INSUFFICIENT_TIER_EVIDENCE",
                }
            )
            continue

        agg_heat = 0.0
        agg_strategy = 0.0
        agg_pressure = 0.0
        agg_tier_conf = 0.0
        primary_tier = valid_items[0][0]
        best_w = -1.0

        for tid, weight in valid_items:
            norm_w = weight / total_w
            t_rep = tier_index[tid]
            agg_heat += norm_w * float(t_rep["scores"]["HEAT"])
            agg_strategy += norm_w * float(t_rep["scores"]["STRATEGY"])
            agg_pressure += norm_w * float(t_rep["scores"]["BOTTLENECK_PRESSURE"])
            agg_tier_conf += norm_w * float(t_rep["usable_confidence_pct"])
            if weight > best_w:
                best_w = weight
                primary_tier = tid

        entity_modifier = (qualification_moat * neutral) + (balance_sheet_resilience * neutral)
        adjusted_strategy = clamp_bounds(
            (agg_strategy * neutral) + ((entity_modifier * scale_max) * neutral),
            0.0,
            scale_max,
        )
        usable_conf = clamp_bounds(
            (agg_tier_conf * neutral) + ((evidence_completeness * scale_max) * neutral),
            0.0,
            scale_max,
        )
        meets_floor = usable_conf >= confidence_floor

        high_floor = float(scaling["high_pressure_band_floor"])
        if not meets_floor:
            disposition = "BELOW_USABLE_CONFIDENCE_FLOOR"
        elif adjusted_strategy >= confidence_floor and agg_pressure >= high_floor:
            disposition = "HIGH_PRIORITY_BOTTLENECK_RESEARCH"
        else:
            disposition = "MONITOR_CAPACITY_CYCLE"

        results.append(
            {
                "entity_id": str(entity.get("entity_id", entity.get("ticker", "UNKNOWN"))),
                "primary_tier": primary_tier,
                "scores": {
                    "HEAT": round(agg_heat, digits),
                    "STRATEGY": round(adjusted_strategy, digits),
                    "BOTTLENECK_PRESSURE": round(agg_pressure, digits),
                },
                "usable_confidence_pct": round(usable_conf, digits),
                "meets_usable_confidence_floor": meets_floor,
                "research_disposition": disposition,
            }
        )

    results.sort(
        key=lambda row: (
            row["meets_usable_confidence_floor"],
            row["scores"]["STRATEGY"],
            row["scores"]["BOTTLENECK_PRESSURE"],
            row["scores"]["HEAT"],
        ),
        reverse=True,
    )
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the Physical-AI supply-chain rebound and 10-tier bottleneck engine."
    )
    parser.add_argument("--grid", default="config/physical_ai_rebound_grid.json")
    parser.add_argument("--regime", default=None)
    parser.add_argument("--efficiency-gain-x", type=float, default=None)
    parser.add_argument("--task-volume-elasticity", type=float, default=None)
    parser.add_argument("--tariff-shock-intensity", type=float, default=None)
    parser.add_argument("--entities", default=None)
    args = parser.parse_args(argv)

    overrides: dict[str, float] = {}
    if args.efficiency_gain_x is not None:
        overrides["efficiency_gain_x"] = args.efficiency_gain_x
    if args.task_volume_elasticity is not None:
        overrides["task_volume_elasticity"] = args.task_volume_elasticity
    if args.tariff_shock_intensity is not None:
        overrides["tariff_shock_intensity"] = args.tariff_shock_intensity

    grid = PhysicalAiReboundGrid.from_path(args.grid, regime_name=args.regime)
    report = propagate_supply_chain_rebound(grid, overrides=overrides)

    if args.entities:
        payload = json.loads(Path(args.entities).read_text(encoding="utf-8"))
        entities = payload.get("supply_chain_profiles", payload.get("entities", []))
        report["entity_exposures"] = evaluate_entity_bottleneck_exposure(entities, report, grid)

    json_indent = int(grid.spec["analog_scaling"]["round_digits"])
    print(json.dumps(report, indent=json_indent, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
