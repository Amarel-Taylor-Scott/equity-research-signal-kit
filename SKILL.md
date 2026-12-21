---
name: equity-research-signal-kit
description: Score 0-100 equity factors and 10-tier AI rebound bottlenecks.
version: 0.2.0
license: MIT
metadata:
  equity_grid: config/equity_grid.json
  rebound_grid: config/physical_ai_rebound_grid.json
---

# equity-research-signal-kit

Run deterministic, offline `0-100` multi-factor watchlist scoring, slippage-adjusted walk-forward backtests, fail-closed primary-filing citation checks, and 10-tier Physical-AI Jevons-rebound supply-chain bottleneck propagation using pure Python 3.10+ standard library modules.

> Research and analytical engineering toolkit only; not financial or investment advice.

## Guarantees and Grid Governance

- Pure Python 3.10+ standard library (`argparse`, `copy`, `json`, `math`, `pathlib`): zero third-party runtime packages and zero network calls.
- Zero hardcoded operational magic numbers in `src/` and `equity_kit/`: all weights, bounds, scaling constants, slippage basis points, and the `70.0%` default usable confidence floor resolve from `config/equity_grid.json` and `config/physical_ai_rebound_grid.json`.
- Lifecycle-verified `NodeGrid` (`PhysicalAiReboundGrid`): enforces promoted cell lineage (`represented` -> `promoted`) and performs dynamic boundary auto-expansion when empirical overrides exceed initial parameter bounds.

## Deterministic CLI Workflow

```bash
# 1. Unified watchlist scoring, backtesting, claim audit, and 10-tier Physical-AI rebound report
PYTHONPATH=.:src python3 -m equity_kit.cli \
  --input examples/sample_watchlist.json \
  --grid config/equity_grid.json \
  --rebound-grid config/physical_ai_rebound_grid.json

# 2. Standalone 10-tier Jevons rebound and manufacturing bottleneck simulation
PYTHONPATH=src python3 -m physical_ai_rebound.engine \
  --grid config/physical_ai_rebound_grid.json \
  --regime jevons_agentic_expansion \
  --efficiency-gain-x 4.0 \
  --task-volume-elasticity 1.45 \
  --entities examples/sample_watchlist.json

# 3. Verify pytest and unittest conformance gates
PYTHONPATH=.:src python3 -m pytest -v
```

## Continuous `0-100` Analog Scores and Confidence Floor

`propagate_supply_chain_rebound()` and `evaluate_entity_bottleneck_exposure()` emit three continuous `0.00 - 100.00` analog signals across all 10 physical tiers (`grid_power_hvdc`, `thermal_composites_liquid_cooling`, `optical_photonics_interconnects`, `lithography_photomasks`, `cowos_substrate_packaging`, `hbm_high_density_storage`, `critical_minerals_alloys`, `nuclear_fuel_cycle`, `autonomous_industrial_robotics_drones`, `domestic_fab_reshoring_tariff_elasticity`):

| Analog Signal | Range | Physical & Analytical Interpretation |
| --- | --- | --- |
| `HEAT` | `0.0 - 100.0` | Near-term Jevons rebound demand torque, bottleneck coupling, and backlog momentum |
| `STRATEGY` | `0.0 - 100.0` | Structural durability from qualification lag moats, irreducible physical floor, reshoring insulation, and primary evidence |
| `BOTTLENECK_PRESSURE` | `0.0 - 100.0` | Capacity utilization knee saturation, lead-time stretch, supplier HHI concentration, and qualification barriers |
| `usable_confidence_pct` | `0.0 - 100.0` | Primary-filing coverage, backlog clarity, and telemetry freshness (`>= 70.0%` default usable confidence floor) |

## Reference Files

- Overview and disclaimer: [README.md](README.md)
- Multi-factor and backtest grid: [config/equity_grid.json](config/equity_grid.json)
- 10-tier Physical-AI rebound grid: [config/physical_ai_rebound_grid.json](config/physical_ai_rebound_grid.json)
- Synthetic fixture: [examples/sample_watchlist.json](examples/sample_watchlist.json)
- LLM context index: [llms.txt](llms.txt)
- Clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License: [LICENSE](LICENSE)
