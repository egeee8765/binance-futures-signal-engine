from app.indicators import ema, rsi, atr, macd_histogram

def test_ema_requires_full_period_and_returns_latest_series():
    assert ema([1, 2], 3) == []
    values = ema([1, 2, 3, 4], 3)
    assert len(values) == 2
    assert values[0] == 2

def test_rsi_uptrend_is_100():
    assert rsi(list(range(20))) == 100.0

def test_atr_is_positive_for_valid_candles():
    candles = [{"high": 11+i, "low": 9+i, "close": 10+i} for i in range(20)]
    assert atr(candles) > 0

def test_macd_histogram_available_with_sufficient_history():
    assert macd_histogram([100+i*0.2 for i in range(60)]) is not None
