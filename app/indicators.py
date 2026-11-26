def ema(values, period):
    if len(values) < period:
        return []
    alpha = 2 / (period + 1)
    result = [sum(values[:period]) / period]
    for value in values[period:]:
        result.append(value * alpha + result[-1] * (1 - alpha))
    return result

def rsi(values, period=14):
    if len(values) <= period:
        return None
    changes = [values[i] - values[i-1] for i in range(1, len(values))]
    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for i in range(period, len(changes)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    if avg_loss == 0:
        return 100.0
    if avg_gain == 0:
        return 0.0
    return 100 - (100 / (1 + avg_gain / avg_loss))

def atr(candles, period=14):
    if len(candles) <= period:
        return None
    trs = []
    for i in range(1, len(candles)):
        candle, previous_close = candles[i], candles[i-1]["close"]
        trs.append(max(candle["high"]-candle["low"], abs(candle["high"]-previous_close), abs(candle["low"]-previous_close)))
    return sum(trs[-period:]) / period

def macd_histogram(values):
    fast, slow = ema(values, 12), ema(values, 26)
    if not fast or not slow:
        return None
    aligned_fast = fast[-len(slow):]
    line = [a-b for a,b in zip(aligned_fast, slow)]
    signal = ema(line, 9)
    if not signal:
        return None
    return line[-1] - signal[-1]
