"""Multi-factor equity signal scoring and forward-odds ranking (stdlib-only)."""
from __future__ import annotations

import math
from typing import Any


def clamp_unit(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def score_security(row: dict[str, Any], grid: dict[str, Any]) -> dict[str, Any]:
    """Compute a transparent, grid-weighted composite research score (0 to 100)."""
    weights = grid["weights"]
    ret_6m = float(row.get("return_6m", 0.0))
    vol = max(0.05, float(row.get("volatility_ann", 0.35)))
    buys = max(0.0, float(row.get("insider_buys_usd", 0.0)))
    sells = max(0.0, float(row.get("insider_sells_usd", 0.0)))
    bottleneck = clamp_unit(float(row.get("bottleneck_score", 0.5)))
    ev_ebitda = max(1.0, float(row.get("ev_ebitda", 15.0)))
    peer_ev = max(1.0, float(row.get("peer_median_ev_ebitda", 15.0)))

    # Risk-adjusted momentum mapped smoothly into [0, 1]
    sharpe_proxy = ret_6m / vol
    momentum_norm = clamp_unit(0.5 + (sharpe_proxy / 3.0))

    # Insider net-buy imbalance ratio in [0, 1]
    total_insider = buys + sells
    insider_norm = 0.5 if total_insider <= 0.0 else clamp_unit(buys / total_insider)

    # Valuation discount relative to peer median EV/EBITDA
    val_ratio = peer_ev / ev_ebitda
    valuation_norm = clamp_unit(val_ratio / 1.5)

    # Stability favors lower annualized volatility
    stability_norm = clamp_unit(1.0 - (vol / 1.0))

    composite = (
        momentum_norm * float(weights["momentum"])
        + insider_norm * float(weights["insider_imbalance"])
        + bottleneck * float(weights["bottleneck_moat"])
        + valuation_norm * float(weights["valuation_discipline"])
        + stability_norm * float(weights["risk_stability"])
    )
    score_100 = round(composite * 100.0, 2)
    tier = "HIGH_CONVICTION" if score_100 >= 70.0 else ("WATCHLIST" if score_100 >= 50.0 else "AVOID_OR_WAIT")
    return {
        "ticker": str(row.get("ticker", "UNKNOWN")),
        "sector": str(row.get("sector", "")),
        "composite_score": score_100,
        "tier": tier,
        "factors": {
            "momentum": round(momentum_norm, 3),
            "insider_imbalance": round(insider_norm, 3),
            "bottleneck_moat": round(bottleneck, 3),
            "valuation_discipline": round(valuation_norm, 3),
            "risk_stability": round(stability_norm, 3),
        },
        "risk_adjusted_return_proxy": round(sharpe_proxy, 3),
    }


def rank_watchlist(rows: list[dict[str, Any]], grid: dict[str, Any]) -> list[dict[str, Any]]:
    scored = [score_security(r, grid) for r in rows]
    scored.sort(key=lambda x: x["composite_score"], reverse=True)
    return scored


def verify_research_claims(claims: list[dict[str, Any]], grid: dict[str, Any]) -> dict[str, Any]:
    """Fail-closed citation gate rejecting claims without primary filing evidence."""
    req = list(grid["verification"]["required_fields"])
    prefixes = tuple(grid["verification"]["allowed_url_prefixes"])
    verified: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for c in claims:
        missing = [f for f in req if not str(c.get(f, "")).strip()]
        url = str(c.get("source_url", "")).strip()
        bad_url = not any(url.startswith(pref) for pref in prefixes) if url else True
        if missing or bad_url:
            rejected.append({**c, "rejection_reasons": missing + (["invalid_source_url"] if bad_url else [])})
        else:
            verified.append({**c, "verification_status": "PRIMARY_SOURCE_ATTACHED"})
    return {
        "verified_count": len(verified),
        "rejected_count": len(rejected),
        "verified": verified,
        "rejected": rejected,
    }


def run_walkforward_backtest(daily_returns: list[float], grid: dict[str, Any]) -> dict[str, Any]:
    """Zero-lookahead equity curve and risk-metrics evaluator with slippage."""
    bt = grid["backtest"]
    slippage = float(bt["slippage_bps"]) / 10000.0
    ann_days = float(bt["annual_trading_days"])
    rf_daily = float(bt["risk_free_annual"]) / ann_days

    if not daily_returns:
        return {"periods": 0, "total_return_pct": 0.0, "max_drawdown_pct": 0.0, "sharpe": 0.0, "win_rate_pct": 0.0}

    net_rets = [float(r) - slippage for r in daily_returns]
    equity = 1.0
    peak = 1.0
    max_dd = 0.0
    wins = 0
    for r in net_rets:
        equity *= 1.0 + r
        if equity > peak:
            peak = equity
        dd = (peak - equity) / peak if peak > 0.0 else 0.0
        if dd > max_dd:
            max_dd = dd
        if r > 0.0:
            wins += 1

    mean_r = sum(net_rets) / float(len(net_rets))
    var = sum((r - mean_r) ** 2 for r in net_rets) / float(max(1, len(net_rets) - 1))
    std = math.sqrt(var)
    sharpe = 0.0 if std <= 0.0 else ((mean_r - rf_daily) / std) * math.sqrt(ann_days)

    return {
        "periods": len(net_rets),
        "total_return_pct": round((equity - 1.0) * 100.0, 2),
        "max_drawdown_pct": round(max_dd * 100.0, 2),
        "sharpe": round(sharpe, 2),
        "win_rate_pct": round((float(wins) / float(len(net_rets))) * 100.0, 2),
    }
