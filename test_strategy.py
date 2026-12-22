import unittest

from backtest import backtest
from strategy import get_signals, rsi, sma


class StrategyTests(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])

    def test_rsi_extremes(self):
        self.assertEqual(rsi(list(range(1, 30)))[-1], 100)
        self.assertEqual(rsi(list(range(30, 1, -1)))[-1], 0)
        self.assertEqual(rsi([5] * 30)[-1], 50)

    def test_buy_then_sell(self):
        down = [100 - i for i in range(30)]
        up = [71 + (i if i % 3 else i - 2) for i in range(1, 40)]
        fall = [up[-1] - 2 * i for i in range(1, 30)]
        trades = [s for s in get_signals(down + up + fall) if s != "HOLD"]
        self.assertEqual(trades, ["BUY", "SELL"])

    def test_rsi_blocks_buy(self):
        # A sudden straight-up jump crosses over while RSI is above 70.
        self.assertNotIn("BUY", get_signals([100] * 30 + [150, 200, 250]))

    def test_too_little_data(self):
        self.assertEqual(get_signals([1, 2, 3]), ["HOLD"] * 3)

    def test_backtest_flat_market(self):
        result = backtest([100] * 50)
        self.assertEqual(result["final_value"], 10_000)
        self.assertEqual(result["trades"], 0)


if __name__ == "__main__":
    unittest.main()
