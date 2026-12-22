"""Test the strategy on past prices: python3 backtest.py prices.csv

The CSV needs a "close" column, with the oldest day first.
Fees and slippage are not included.
"""
import csv
import sys

from strategy import get_signals


def backtest(prices, cash=10_000):
    start = cash
    shares = 0
    trades = 0
    signals = get_signals(prices)

    # Yesterday's signal is traded at today's price, so we never use
    # information we would not have had yet.
    for i in range(1, len(prices)):
        if signals[i - 1] == "BUY" and shares == 0:
            shares = cash / prices[i]
            cash = 0
            trades += 1
        elif signals[i - 1] == "SELL" and shares > 0:
            cash = shares * prices[i]
            shares = 0
            trades += 1

    final = cash + shares * prices[-1]
    return {
        "final_value": final,
        "return_pct": (final / start - 1) * 100,
        "buy_and_hold_pct": (prices[-1] / prices[0] - 1) * 100,
        "trades": trades,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 backtest.py prices.csv")
    with open(sys.argv[1], newline="") as file:
        prices = [float(row["close"]) for row in csv.DictReader(file)]
    if not prices:
        sys.exit("That file has no prices in it.")

    result = backtest(prices)
    print(f"Final value:   ${result['final_value']:,.2f}")
    print(f"Strategy:      {result['return_pct']:.2f}%")
    print(f"Buy and hold:  {result['buy_and_hold_pct']:.2f}%")
    print(f"Trades:        {result['trades']}")
