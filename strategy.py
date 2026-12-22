"""Trading rules only: no internet and no orders, so they are easy to test."""

FAST = 9
SLOW = 21
RSI_PERIOD = 14
RSI_LIMIT = 70


def sma(prices, period):
    """Simple moving average, using a sliding window. None = not enough data."""
    result = []
    window_sum = 0
    for i, price in enumerate(prices):
        window_sum += price
        if i >= period:
            window_sum -= prices[i - period]
        result.append(window_sum / period if i >= period - 1 else None)
    return result


def rsi(prices, period=RSI_PERIOD):
    """Relative Strength Index (0 to 100), using Wilder's smoothing."""
    result = [None] * len(prices)
    if len(prices) <= period:
        return result

    changes = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    avg_gain = sum(max(c, 0) for c in changes[:period]) / period
    avg_loss = sum(max(-c, 0) for c in changes[:period]) / period
    result[period] = _to_rsi(avg_gain, avg_loss)

    for i in range(period, len(changes)):
        avg_gain = (avg_gain * (period - 1) + max(changes[i], 0)) / period
        avg_loss = (avg_loss * (period - 1) + max(-changes[i], 0)) / period
        result[i + 1] = _to_rsi(avg_gain, avg_loss)
    return result


def _to_rsi(avg_gain, avg_loss):
    if avg_gain == 0 and avg_loss == 0:
        return 50  # price never moved
    return 100 * avg_gain / (avg_gain + avg_loss)


def get_signals(prices):
    """Return "BUY", "SELL" or "HOLD" for every day in prices."""
    fast, slow, strength = sma(prices, FAST), sma(prices, SLOW), rsi(prices)
    signals = ["HOLD"] * len(prices)

    for i in range(SLOW, len(prices)):
        was_above = fast[i - 1] > slow[i - 1]
        is_above = fast[i] > slow[i]
        if is_above and not was_above and strength[i] < RSI_LIMIT:
            signals[i] = "BUY"
        elif was_above and not is_above:
            signals[i] = "SELL"
    return signals
