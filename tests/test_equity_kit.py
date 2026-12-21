from __future__ import annotations

import json
from pathlib import Path
import unittest

from equity_kit.signals import rank_watchlist, run_walkforward_backtest, verify_research_claims

REPO_ROOT = Path(__file__).resolve().parent.parent


class EquityKitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads((REPO_ROOT / "config" / "equity_grid.json").read_text(encoding="utf-8"))
        self.sample = json.loads(
            (REPO_ROOT / "examples" / "sample_watchlist.json").read_text(encoding="utf-8")
        )

    def test_ranking_separates_high_conviction_from_hype(self) -> None:
        ranked = rank_watchlist(self.sample["watchlist"], self.grid)
        self.assertEqual(ranked[0]["ticker"], "ACME")
        self.assertEqual(ranked[-1]["ticker"], "HYPE_DEMO")
        self.assertGreater(ranked[0]["composite_score"], ranked[-1]["composite_score"])

    def test_claim_verifier_fails_closed_on_missing_source(self) -> None:
        audit = verify_research_claims(self.sample["claims"], self.grid)
        self.assertEqual(audit["verified_count"], 1)
        self.assertEqual(audit["rejected_count"], 1)

    def test_walkforward_backtest_metrics(self) -> None:
        bt = run_walkforward_backtest(self.sample["watchlist"][0]["daily_returns"], self.grid)
        self.assertEqual(bt["periods"], 10)
        self.assertGreater(bt["total_return_pct"], 0.0)
        self.assertGreaterEqual(bt["max_drawdown_pct"], 0.0)


if __name__ == "__main__":
    unittest.main()
