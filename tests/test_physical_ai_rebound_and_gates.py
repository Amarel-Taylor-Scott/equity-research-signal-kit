"""Unit tests and Rule 01/02 + hygiene conformance gates for Physical-AI supply-chain rebound engine."""
from __future__ import annotations

import ast
import copy
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import re
import unittest

from equity_kit.cli import main as equity_cli_main
from physical_ai_rebound.engine import (
    PhysicalAiReboundGrid,
    ReboundGridGovernanceError,
    evaluate_entity_bottleneck_exposure,
    main as rebound_cli_main,
    propagate_supply_chain_rebound,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
ALLOWED_AST_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}

PROHIBITED_DOMAIN_TOKENS = (
    "real_estate",
    "realestate",
    "mortgage",
    "parcel",
    "healthcare",
    "hospital",
    "clinical",
    "fintech",
    "banking",
    "ecommerce",
    "hospitality",
    "hotel",
    "retail",
    "logistics",
    "shipment",
    "automotive",
    "insurance",
    "telecom",
    "biotech",
    "pharma",
    "legal",
    "lawsuit",
    "payroll",
    "accounting",
    "brokerage",
)

EXPECTED_TEN_TIERS = {
    "grid_power_hvdc",
    "thermal_composites_liquid_cooling",
    "optical_photonics_interconnects",
    "lithography_photomasks",
    "cowos_substrate_packaging",
    "hbm_high_density_storage",
    "critical_minerals_alloys",
    "nuclear_fuel_cycle",
    "autonomous_industrial_robotics_drones",
    "domestic_fab_reshoring_tariff_elasticity",
}

CAMEL_RE = re.compile(r"([a-z0-9])([A-Z])")
SPLIT_RE = re.compile(r"[^A-Za-z0-9]+")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
HOME_PATH_RE = re.compile(r"/" + "home/[a-z0-9_.-]+/", re.IGNORECASE)


def _iter_repo_files() -> list[Path]:
    excluded = {".git", "__pycache__", ".pytest_cache", "equity_research_signal_kit.egg-info"}
    out: list[Path] = []
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in excluded or part.endswith(".egg-info") for part in path.parts):
            continue
        out.append(path)
    return out


def _scan_zero_magic_literals(py_files: list[Path]) -> list[dict[str, object]]:
    violations: list[dict[str, object]] = []
    for path in py_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        skip_ids: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                op_node = node.operand
                if (
                    isinstance(op_node, ast.Constant)
                    and isinstance(op_node.value, (int, float))
                    and not isinstance(op_node.value, bool)
                    and (-op_node.value) in ALLOWED_AST_NUMERIC_IDENTITIES
                ):
                    skip_ids.add(id(op_node))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, (int, float, complex))
                and not isinstance(node.value, bool)
                and id(node) not in skip_ids
            ):
                if node.value not in ALLOWED_AST_NUMERIC_IDENTITIES:
                    violations.append(
                        {
                            "path": str(path.relative_to(REPO_ROOT)),
                            "line": node.lineno,
                            "value": node.value,
                        }
                    )
    return violations


def _tokenize_identifier(text: str) -> set[str]:
    spaced = CAMEL_RE.sub(r"\1_\2", text)
    return {tok.lower() for tok in SPLIT_RE.split(spaced) if tok}


class PhysicalAiReboundAndConformanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid_path = REPO_ROOT / "config" / "physical_ai_rebound_grid.json"
        self.sample_path = REPO_ROOT / "examples" / "sample_watchlist.json"
        self.equity_grid_path = REPO_ROOT / "config" / "equity_grid.json"

    def test_ten_physical_tiers_and_jevons_rebound_math(self) -> None:
        grid = PhysicalAiReboundGrid.from_path(self.grid_path)
        report = propagate_supply_chain_rebound(grid)
        self.assertEqual(report["tier_count"], 10)
        tier_ids = {t["tier_id"] for t in report["tiers"]}
        self.assertEqual(tier_ids, EXPECTED_TEN_TIERS)
        self.assertTrue(report["jevons_rebound_kinematics"]["jevons_rebound_active"])
        self.assertGreater(report["jevons_rebound_kinematics"]["net_compute_demand_multiplier"], 1.0)
        for tier in report["tiers"]:
            for score_key in ("HEAT", "STRATEGY", "BOTTLENECK_PRESSURE"):
                val = tier["scores"][score_key]
                self.assertGreaterEqual(val, 0.0)
                self.assertLessEqual(val, 100.0)
            self.assertEqual(tier["usable_confidence_floor_pct"], 70.0)
            self.assertTrue(tier["meets_usable_confidence_floor"])

    def test_compression_digestion_stress_preserves_physical_floor(self) -> None:
        grid = PhysicalAiReboundGrid.from_path(
            self.grid_path,
            regime_name="compression_digestion_stress",
        )
        report = propagate_supply_chain_rebound(grid)
        self.assertFalse(report["jevons_rebound_kinematics"]["jevons_rebound_active"])
        self.assertLess(report["jevons_rebound_kinematics"]["net_compute_demand_multiplier"], 1.0)
        for tier in report["tiers"]:
            self.assertGreater(tier["tier_demand_multiplier"], 0.6)

    def test_grid_governance_rejects_unpromoted_regime_and_auto_expands_bounds(self) -> None:
        grid = PhysicalAiReboundGrid.from_path(self.grid_path)
        bad_spec = copy.deepcopy(grid.spec)
        bad_spec["regimes"]["jevons_agentic_expansion"]["stage"] = "proposed"
        with self.assertRaises(ReboundGridGovernanceError):
            PhysicalAiReboundGrid(bad_spec)

        expanded = propagate_supply_chain_rebound(
            grid,
            overrides={"efficiency_gain_x": 128.0},
            auto_expand=True,
        )
        self.assertEqual(len(expanded["boundary_expansions"]), 1)
        self.assertEqual(expanded["boundary_expansions"][0]["axis"], "efficiency_gain_x")
        self.assertGreaterEqual(expanded["generation"], 2)

    def test_entity_exposure_enforces_70_pct_usable_confidence_floor(self) -> None:
        grid = PhysicalAiReboundGrid.from_path(self.grid_path)
        rebound = propagate_supply_chain_rebound(grid)
        sample = json.loads(self.sample_path.read_text(encoding="utf-8"))
        exposures = evaluate_entity_bottleneck_exposure(
            sample["supply_chain_profiles"],
            rebound,
            grid,
        )
        by_id = {row["entity_id"]: row for row in exposures}
        self.assertTrue(by_id["ACME"]["meets_usable_confidence_floor"])
        self.assertGreaterEqual(by_id["ACME"]["usable_confidence_pct"], 70.0)
        self.assertFalse(by_id["HYPE_DEMO"]["meets_usable_confidence_floor"])
        self.assertEqual(by_id["HYPE_DEMO"]["research_disposition"], "BELOW_USABLE_CONFIDENCE_FLOOR")

    def test_cli_entrypoints_emit_valid_json(self) -> None:
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            rc1 = rebound_cli_main(
                [
                    "--grid",
                    str(self.grid_path),
                    "--entities",
                    str(self.sample_path),
                ]
            )
        self.assertEqual(rc1, 0)
        doc1 = json.loads(buf1.getvalue())
        self.assertEqual(doc1["tier_count"], 10)
        self.assertEqual(len(doc1["entity_exposures"]), 3)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = equity_cli_main(
                [
                    "--input",
                    str(self.sample_path),
                    "--grid",
                    str(self.equity_grid_path),
                    "--rebound-grid",
                    str(self.grid_path),
                ]
            )
        self.assertEqual(rc2, 0)
        doc2 = json.loads(buf2.getvalue())
        self.assertIn("physical_ai_rebound", doc2)
        self.assertEqual(doc2["physical_ai_rebound"]["tier_count"], 10)

    def test_rule01_zero_hardcoded_values_ast_gate(self) -> None:
        operational_py = sorted((REPO_ROOT / "src").rglob("*.py")) + sorted(
            (REPO_ROOT / "equity_kit").rglob("*.py")
        )
        self.assertGreaterEqual(len(operational_py), 5)
        violations = _scan_zero_magic_literals(operational_py)
        self.assertEqual(violations, [], f"Rule 01 AST magic literal violations: {violations}")

    def test_rule02_domain_agnostic_naming_and_clean_room_hygiene(self) -> None:
        em_dash = chr(int("2014", 16))
        en_dash = chr(int("2013", 16))
        banned_daemon = "oll" + "ama"
        banned_port = "127.0.0.1:" + "11434"
        violations: list[str] = []

        for path in _iter_repo_files():
            rel = str(path.relative_to(REPO_ROOT))
            text = path.read_text(encoding="utf-8")
            self.assertNotIn(em_dash, text, f"Em dash found in {rel}")
            self.assertNotIn(en_dash, text, f"En dash found in {rel}")
            self.assertNotIn(banned_daemon, text.lower(), f"Forbidden local daemon in {rel}")
            self.assertNotIn(banned_port, text, f"Forbidden local daemon port in {rel}")
            self.assertIsNone(HOME_PATH_RE.search(text), f"Local home path leaked in {rel}")
            if path.name != Path(__file__).name:
                self.assertIsNone(EMAIL_RE.search(text), f"Email PII found in {rel}")

            if path.parent.name == "tests":
                continue

            file_tokens = _tokenize_identifier(path.name)
            lower_name = path.name.lower()
            for banned in PROHIBITED_DOMAIN_TOKENS:
                if ("_" in banned and banned in lower_name) or (banned in file_tokens):
                    violations.append(f"Filename violation {rel}: {banned}")

            if path.suffix == ".py":
                tree = ast.parse(text, filename=str(path))
                for node in ast.walk(tree):
                    if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                        sym_tokens = _tokenize_identifier(node.name)
                        lower_sym = node.name.lower()
                        for banned in PROHIBITED_DOMAIN_TOKENS:
                            if ("_" in banned and banned in lower_sym) or (banned in sym_tokens):
                                violations.append(
                                    f"Symbol violation {rel}:{node.lineno} {node.name} -> {banned}"
                                )
            elif path.suffix == ".json":
                doc = json.loads(text)
                for key in ("schema_id", "grid_id"):
                    val = str(doc.get(key, "")).lower()
                    for banned in PROHIBITED_DOMAIN_TOKENS:
                        if banned in val:
                            violations.append(f"JSON {key} violation in {rel}: {banned}")

        self.assertEqual(violations, [], f"Rule 02 naming violations: {violations}")


if __name__ == "__main__":
    unittest.main()


    def test_materials_substrate_fom_and_bom_hhi(self) -> None:
        from equity_kit import MaterialsSupplyGrid, evaluate_bom_echelon_bottlenecks
        mgrid = MaterialsSupplyGrid.from_path(REPO_ROOT / "config" / "materials_supply_grid.json")
        rep = evaluate_bom_echelon_bottlenecks(mgrid)
        self.assertEqual(len(rep["substrate_rankings"]), 4)
        self.assertEqual(rep["substrate_rankings"][0]["material_id"], "sic_single_crystal_4h")
        self.assertEqual(len(rep["bom_bottlenecks"]), 4)
