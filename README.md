# equity-research-signal-kit

Stdlib-only, grid-governed multi-factor equity research and Physical-AI supply-chain rebound toolkit: continuous `0-100` composite factor scoring, slippage-adjusted walk-forward backtesting, fail-closed primary-filing claim verification, and a 10-tier Jevons-paradox manufacturing bottleneck propagation engine.

> Disclaimer: Clean-room quantitative and physical-systems research toolkit for educational, engineering, and analytical workflows only. Nothing in this repository constitutes financial, investment, legal, or trading advice, nor a recommendation to buy or sell any security.

## Core Capabilities

- **Physical-AI Supply-Chain & Manufacturing Rebound Bottleneck Engine (`src/physical_ai_rebound/engine.py`, `config/physical_ai_rebound_grid.json`):** Models the Jevons-paradox token-compression rebound (`efficiency_gain_x` vs `task_volume_elasticity`) propagating demand across 10 physical manufacturing and infrastructure tiers:
  1. `grid_power_hvdc` (grid power, HVDC transmission, switchgear, transformers)
  2. `thermal_composites_liquid_cooling` (metal-matrix thermal composites and direct liquid cooling)
  3. `optical_photonics_interconnects` (co-packaged optics, InP lasers, silicon photonics interconnects)
  4. `lithography_photomasks` (EUV/DUV lithography, photomasks, process metrology)
  5. `cowos_substrate_packaging` (2.5D/3D CoWoS interposers and ABF packaging substrates)
  6. `hbm_high_density_storage` (HBM TSV die-stacking and high-density enterprise storage)
  7. `critical_minerals_alloys` (refined copper, SiC feedstock, rare-earth magnets, specialty alloys)
  8. `nuclear_fuel_cycle` (baseload fission, uranium conversion, HALEU fuel fabrication)
  9. `autonomous_industrial_robotics_drones` (industrial actuators, robotics, autonomous aerial systems)
  10. `domestic_fab_reshoring_tariff_elasticity` (domestic fab reshoring, qualification moats, tariff pass-through elasticity)
- **Continuous `0-100` Analog `HEAT / STRATEGY / BOTTLENECK_PRESSURE` Scores:** Emits continuous `0.00 - 100.00` analog scores per tier and per entity exposure profile paired with a `70.0%` default usable confidence floor (`usable_confidence_floor_pct`).
- **Continuous `0-100` Multi-Factor Equity Scoring (`config/equity_grid.json`):** Transparent weights across `momentum`, `insider_imbalance`, `bottleneck_moat`, `valuation_discipline`, and `risk_stability`.
- **Walk-Forward Backtest Evaluator & Fail-Closed Filing Verifier:** Computes net-of-slippage total return, maximum drawdown, annualized Sharpe ratio, and win rate, while quarantining catalyst claims lacking primary SEC/IR citations.

## Quickstart

```bash
# Run unified watchlist scoring, walk-forward backtests, claim verification, and 10-tier rebound propagation
PYTHONPATH=.:src python3 -m equity_kit.cli \
  --input examples/sample_watchlist.json \
  --grid config/equity_grid.json \
  --rebound-grid config/physical_ai_rebound_grid.json

# Run standalone Physical-AI rebound engine under an alternate stress regime
PYTHONPATH=src python3 -m physical_ai_rebound.engine \
  --grid config/physical_ai_rebound_grid.json \
  --regime compression_digestion_stress \
  --entities examples/sample_watchlist.json

# Run unit tests and AST/hygiene conformance gates
PYTHONPATH=.:src python3 -m pytest -v
PYTHONPATH=.:src python3 -m unittest discover -s tests -v
```

## Jevons Rebound and Analog `0-100` Signal Architecture

When compute efficiency improves by `efficiency_gain_x` ($E \ge 1.0$) and demand responds with `task_volume_elasticity` ($\varepsilon$), total task volume scales by $E^{\varepsilon}$ and net compute resource demand scales by $E^{\varepsilon - 1}$. When $\varepsilon > 1.0$, per-token compression triggers a Jevons rebound that shifts physical bottlenecks into irreducible power, thermal dissipation, optical bandwidth, CoWoS/HBM packaging, critical minerals, and qualification-gated domestic manufacturing capacity. Even when $\varepsilon < 1.0$ (`compression_digestion_stress`), each physical tier retains an irreducible `physical_floor_share` plus tariff/reshoring backlog support.

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Related Research Tooling and Multi-Silo Org Brain

- Multi-Silo GitHub & Research Org Brain example: [teleionlabs.com/examples/github-org-brain](https://teleionlabs.com/examples/github-org-brain)
- [Teleion Labs](https://teleionlabs.com/): Your Org Brain is a combined graph and vector database that supercharges your bots and agents.
- Open-Core Analog Org Brain Generator: [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)

## License

Released under the [MIT License](LICENSE).

## Semiconductor Thermal Substrates & Multi-Echelon Fab BOM Simulator (v0.3.0)

`equity_kit` v0.3.0 also ships `MaterialsSupplyGrid`, `evaluate_substrate_materials`, and `evaluate_bom_echelon_bottlenecks` (`config/materials_supply_grid.json`) to rank wide-bandgap and composite packaging substrates (`4H-SiC`, `AlSiC` 63% SiC metal-matrix composites, `AlN` ceramic carriers, and `OFHC Cu`) on thermal conductivity, die CTE compatibility, and specific stiffness alongside multi-echelon fab BOM utilization knees and Herfindahl-Hirschman (`HHI`) mineral concentration.

- Interactive Browser Simulator: https://amarel-taylor-scott.github.io/playgrounds/physical-ai-supply-chain-and-materials-lab/
- 202K-Row Open Materials & Engineering Parquet Corpus: https://github.com/Amarel-Taylor-Scott/teleion-open-engineering-and-safety-datasets
