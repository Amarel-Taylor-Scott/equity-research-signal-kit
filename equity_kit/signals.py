"""Multi-factor equity signal scoring and forward-odds ranking (stdlib-only, grid-governed)."""
from __future__ import annotations

import math
from typing import Any


def clamp_unit(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def score_security(row: dict[str, Any], grid: dict[str, Any]) -> dict[str, Any]:
    """Compute a transparent, grid-weighted composite research score (0 to 100)."""
    weights = grid["weights"]
    sc = grid["scoring"]

    scale_max = float(sc["scale_max"])
    midpoint = float(sc["neutral_midpoint"])
    vol_floor = float(sc["volatility_floor"])
    default_vol = float(sc["default_volatility_ann"])
    default_bottleneck = float(sc["default_bottleneck_score"])
    ev_floor = float(sc["ev_ebitda_floor"])
    default_ev = float(sc["default_ev_ebitda"])
    sharpe_div = float(sc["sharpe_scale_divisor"])
    val_div = float(sc["valuation_ratio_divisor"])
    high_floor = float(sc["high_conviction_floor"])
    watch_floor = float(sc["watchlist_floor"])
    digits_score = int(sc["round_digits_score"])
    digits_factor = int(sc["round_digits_factor"])

    ret_6m = float(row.get("return_6m", 0.0))
    vol = max(vol_floor, float(row.get("volatility_ann", default_vol)))
    buys = max(0.0, float(row.get("insider_buys_usd", 0.0)))
    sells = max(0.0, float(row.get("insider_sells_usd", 0.0)))
    bottleneck = clamp_unit(float(row.get("bottleneck_score", default_bottleneck)))
    ev_ebitda = max(ev_floor, float(row.get("ev_ebitda", default_ev)))
    peer_ev = max(ev_floor, float(row.get("peer_median_ev_ebitda", default_ev)))

    sharpe_proxy = ret_6m / vol
    momentum_norm = clamp_unit(midpoint + (sharpe_proxy / sharpe_div))

    total_insider = buys + sells
    insider_norm = midpoint if total_insider <= 0.0 else clamp_unit(buys / total_insider)

    val_ratio = peer_ev / ev_ebitda
    valuation_norm = clamp_unit(val_ratio / val_div)

    stability_norm = clamp_unit(1.0 - (vol / 1.0))

    composite = (
        momentum_norm * float(weights["momentum"])
        + insider_norm * float(weights["insider_imbalance"])
        + bottleneck * float(weights["bottleneck_moat"])
        + valuation_norm * float(weights["valuation_discipline"])
        + stability_norm * float(weights["risk_stability"])
    )
    score_100 = round(composite * scale_max, digits_score)
    tier = (
        "HIGH_CONVICTION"
        if score_100 >= high_floor
        else ("WATCHLIST" if score_100 >= watch_floor else "AVOID_OR_WAIT")
    )
    return {
        "ticker": str(row.get("ticker", "UNKNOWN")),
        "sector": str(row.get("sector", "")),
        "composite_score": score_100,
        "tier": tier,
        "factors": {
            "momentum": round(momentum_norm, digits_factor),
            "insider_imbalance": round(insider_norm, digits_factor),
            "bottleneck_moat": round(bottleneck, digits_factor),
            "valuation_discipline": round(valuation_norm, digits_factor),
            "risk_stability": round(stability_norm, digits_factor),
        },
        "risk_adjusted_return_proxy": round(sharpe_proxy, digits_factor),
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
            rejected.append(
                {**c, "rejection_reasons": missing + (["invalid_source_url"] if bad_url else [])}
            )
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
    bps_divisor = float(bt["bps_divisor"])
    pct_scale = float(bt["percent_scale"])
    digits_pct = int(bt["round_digits_pct"])
    slippage = float(bt["slippage_bps"]) / bps_divisor
    ann_days = float(bt["annual_trading_days"])
    rf_daily = float(bt["risk_free_annual"]) / ann_days

    if not daily_returns:
        return {
            "periods": 0,
            "total_return_pct": 0.0,
            "max_drawdown_pct": 0.0,
            "sharpe": 0.0,
            "win_rate_pct": 0.0,
        }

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
    denom = float(max(1, len(net_rets) - 1))
    var = sum((r - mean_r) * (r - mean_r) for r in net_rets) / denom
    std = math.sqrt(var)
    sharpe = 0.0 if std <= 0.0 else ((mean_r - rf_daily) / std) * math.sqrt(ann_days)

    return {
        "periods": len(net_rets),
        "total_return_pct": round((equity - 1.0) * pct_scale, digits_pct),
        "max_drawdown_pct": round(max_dd * pct_scale, digits_pct),
        "sharpe": round(sharpe, digits_pct),
        "win_rate_pct": round((float(wins) / float(len(net_rets))) * pct_scale, digits_pct),
    }
