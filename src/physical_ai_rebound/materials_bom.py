"""Rule 01/02 compliant materials substrate FOM and multi-echelon BOM bottleneck simulator."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any


def _clamp_unit(value: float) -> float:
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return value


class MaterialsSupplyGrid:
    """Declarative NodeGrid loader with bounds validation and dynamic boundary auto-expansion."""

    def __init__(self, spec: dict[str, Any], regime_name: str | None = None) -> None:
        self.spec = copy.deepcopy(spec)
        if self.spec.get("ledger_state") != "verified":
            raise ValueError("Grid ledger_state must be verified")
        self.active_regime_name = regime_name or str(self.spec["active_regime"])
        regimes = self.spec.get("regimes", {})
        if self.active_regime_name not in regimes:
            raise ValueError(f"Unknown regime: {self.active_regime_name}")
        self.regime = regimes[self.active_regime_name]
        if self.regime.get("stage") != "promoted":
            raise ValueError(f"Regime {self.active_regime_name} must be promoted")

    @classmethod
    def from_path(cls, path: Path, regime_name: str | None = None) -> "MaterialsSupplyGrid":
        return cls(json.loads(path.read_text(encoding="utf-8")), regime_name=regime_name)

    def resolve_axis(self, axis: str, override: float | None = None) -> tuple[float, bool]:
        val = float(self.regime[axis]) if override is None else float(override)
        bound = self.spec["parameter_bounds"][axis]
        low = float(bound["low"])
        high = float(bound["high"])
        expanded = False
        if val > high:
            bound["high"] = val * float(bound["auto_expand_multiplier"])
            self.spec["generation"] = int(self.spec["generation"]) + 1
            expanded = True
        if val < low:
            val = low
        return val, expanded


def compute_herfindahl_index(shares: list[float], hhi_max: float) -> float:
    total = sum(shares)
    if total <= 0.0:
        return 0.0
    norm_sq = sum((s / total) * (s / total) for s in shares)
    return norm_sq * hhi_max


def evaluate_substrate_materials(grid: MaterialsSupplyGrid) -> list[dict[str, Any]]:
    sc = grid.spec["scaling"]
    wt = grid.spec["weights"]["substrate_fom"]
    score_max = float(sc["score_max"])
    digits = int(sc["round_digits"])
    target_cte = float(grid.regime["target_die_cte_ppm_k"])
    floor_pct = float(grid.regime["usable_confidence_floor_pct"])

    rows: list[dict[str, Any]] = []
    for mat in grid.spec["materials_catalog"]:
        k_norm = _clamp_unit(float(mat["thermal_conductivity_w_mk"]) / float(sc["ref_conductivity_w_mk"]))
        cte_delta = abs(float(mat["cte_ppm_k"]) - target_cte)
        cte_compat = _clamp_unit(1.0 - (cte_delta / float(sc["max_cte_delta_ppm_k"])))
        stiff = _clamp_unit(float(mat["specific_stiffness_norm"]))
        fom_unit = (
            float(wt["conductivity"]) * k_norm
            + float(wt["cte_compatibility"]) * cte_compat
            + float(wt["specific_stiffness"]) * stiff
        )
        conf = float(mat["evidence_confidence_pct"])
        rows.append(
            {
                "material_id": str(mat["material_id"]),
                "display_name": str(mat["display_name"]),
                "cte_delta_ppm_k": round(cte_delta, digits),
                "figure_of_merit_0_100": round(_clamp_unit(fom_unit) * score_max, digits),
                "usable_confidence_pct": round(conf, digits),
                "meets_usable_confidence_floor": conf >= floor_pct,
            }
        )
    rows.sort(key=lambda r: r["figure_of_merit_0_100"], reverse=True)
    return rows


def evaluate_bom_echelon_bottlenecks(
    grid: MaterialsSupplyGrid,
    demand_surge_override: float | None = None,
) -> dict[str, Any]:
    sc = grid.spec["scaling"]
    wt = grid.spec["weights"]["bom_bottleneck"]
    score_max = float(sc["score_max"])
    digits = int(sc["round_digits"])
    hhi_max = float(sc["hhi_max"])
    surge, expanded = grid.resolve_axis("demand_surge_ratio", demand_surge_override)
    floor_pct = float(grid.regime["usable_confidence_floor_pct"])

    echelon_rows: list[dict[str, Any]] = []
    for ech in grid.spec["bom_echelons"]:
        eff_util = _clamp_unit(float(ech["baseline_utilization"]) * surge)
        knee = float(sc["utilization_knee"])
        span = float(sc["utilization_span"])
        util_stress = _clamp_unit((eff_util - knee) / span) if eff_util > knee else _clamp_unit(eff_util * knee)
        hhi = compute_herfindahl_index([float(x) for x in ech["country_shares"]], hhi_max)
        hhi_norm = _clamp_unit(hhi / hhi_max)
        lead_norm = _clamp_unit((float(ech["lead_time_months"]) * surge) / float(sc["ref_lead_months"]))
        pressure = (
            float(wt["utilization_stress"]) * util_stress
            + float(wt["hhi_concentration"]) * hhi_norm
            + float(wt["lead_time_ratio"]) * lead_norm
        )
        conf = float(ech["evidence_confidence_pct"])
        echelon_rows.append(
            {
                "echelon_id": str(ech["echelon_id"]),
                "display_name": str(ech["display_name"]),
                "herfindahl_index": round(hhi, digits),
                "bottleneck_pressure_0_100": round(_clamp_unit(pressure) * score_max, digits),
                "usable_confidence_pct": round(conf, digits),
                "meets_usable_confidence_floor": conf >= floor_pct,
            }
        )
    echelon_rows.sort(key=lambda r: r["bottleneck_pressure_0_100"], reverse=True)
    return {
        "regime": grid.active_regime_name,
        "generation": int(grid.spec["generation"]),
        "boundary_expanded": expanded,
        "demand_surge_ratio": round(surge, digits),
        "usable_confidence_floor_pct": floor_pct,
        "substrate_rankings": evaluate_substrate_materials(grid),
        "bom_bottlenecks": echelon_rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Physical-AI Materials & BOM Supply-Chain Bottleneck Lab")
    repo_grid = Path(__file__).resolve().parent.parent.parent / "config" / "materials_supply_grid.json"
    pkg_grid = Path(__file__).resolve().parent / "default_grid.json"
    default_grid = repo_grid if repo_grid.is_file() else pkg_grid
    parser.add_argument("--grid", type=Path, default=default_grid)
    parser.add_argument("--regime", type=str, default=None)
    parser.add_argument("--demand-surge", type=float, default=None)
    args = parser.parse_args(argv)
    grid = MaterialsSupplyGrid.from_path(args.grid, regime_name=args.regime)
    report = evaluate_bom_echelon_bottlenecks(grid, demand_surge_override=args.demand_surge)
    print(json.dumps(report, indent=int(grid.spec["scaling"]["round_digits"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
