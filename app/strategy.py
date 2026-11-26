from datetime import datetime, timezone
from app.indicators import ema, rsi, atr, macd_histogram
from app.config import settings
from app.models import Signal
from app.risk import RiskManager

risk_manager = RiskManager(
    equity=settings.initial_equity_usd,
    risk_pct=settings.risk_per_trade_pct,
    daily_limit_pct=settings.daily_loss_limit_pct,
    weekly_limit_pct=settings.weekly_loss_limit_pct,
    max_positions=settings.max_open_positions,
    max_leverage=settings.max_leverage,
)

def build_signal(symbol, candles):
    c5 = [x for x in candles["5m"] if x["closed"]]
    c15 = [x for x in candles["15m"] if x["closed"]]
    c1h = [x for x in candles["1h"] if x["closed"]]
    if min(len(c5), len(c15)) < 60 or len(c1h) < 200:
        return None

    close5 = [x["close"] for x in c5]
    close15 = [x["close"] for x in c15]
    close1h = [x["close"] for x in c1h]
    e50, e200 = ema(close1h, 50), ema(close1h, 200)
    if not e50 or not e200:
        return None

    ema50, ema200 = e50[-1], e200[-1]
    r, mh, a = rsi(close15), macd_histogram(close15), atr(c5)
    ema5_20, ema15_20 = ema(close5, 20), ema(close15, 20)
    if r is None or mh is None or a is None or a <= 0 or not ema5_20 or not ema15_20:
        return None

    last = c5[-1]["close"]
    avg_vol = sum(x["volume"] for x in c5[-21:-1]) / 20
    vol_ratio = c5[-1]["volume"] / avg_vol if avg_vol else 0
    long_score = (
        25 * (ema50 > ema200) + 20 * (r > 50 and mh > 0) +
        15 * (vol_ratio > 1.1) + 15 * (last > ema15_20[-1]) +
        15 * (last > ema5_20[-1]) + 10 * (45 <= r <= 70)
    )
    short_score = (
        25 * (ema50 < ema200) + 20 * (r < 50 and mh < 0) +
        15 * (vol_ratio > 1.1) + 15 * (last < ema15_20[-1]) +
        15 * (last < ema5_20[-1]) + 10 * (30 <= r <= 55)
    )
    side, score = ("LONG", int(long_score)) if long_score >= short_score else ("SHORT", int(short_score))
    if score < settings.signal_score_threshold:
        return None

    stop_dist = 1.5 * a
    leverage = min(settings.default_leverage, settings.max_leverage)
    if side == "LONG":
        stop, target = last-stop_dist, last+3*a
    else:
        stop, target = last+stop_dist, last-3*a
    if stop <= 0 or target <= 0:
        return None

    sizing = risk_manager.size_position(last, stop, leverage)
    if not sizing.get("allowed"):
        return None
    r5 = rsi(close5)
    scalp_confirmed = r5 is not None and vol_ratio >= 1.5 and ((side == "LONG" and r5 >= 55) or (side == "SHORT" and r5 <= 45))
    strategy = "SCALPING" if scalp_confirmed else "DAY_TRADING"
    return Signal(
        symbol=symbol, side=side, strategy=strategy, score=score, entry=last,
        stop_loss=stop, take_profit_1=target, risk_reward=2.0,
        quantity_notional_usd=sizing["notional_usd"], margin_estimate_usd=sizing["margin_usd"],
        risk_usd=sizing["risk_usd"], leverage_reference=leverage,
        created_at=datetime.now(timezone.utc),
        rationale=[f"1h EMA50/200 trend aligned", f"15m RSI={r:.1f}, MACD histogram={mh:.6f}", f"5m relative volume={vol_ratio:.2f}x"],
        invalidation="5m candle closes beyond the stop level or signal expires after 3 candles."
    )
