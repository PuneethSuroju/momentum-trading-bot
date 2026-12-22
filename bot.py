"""Check one stock and place a PAPER trade if there is a signal.

python3 bot.py AAPL            shows the signal, places no order
python3 bot.py AAPL --trade    places a paper order
"""
import argparse
import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, QueryOrderStatus, TimeInForce
from alpaca.trading.requests import GetOrdersRequest, MarketOrderRequest
from dotenv import load_dotenv

from strategy import SLOW, get_signals

DOLLARS_PER_TRADE = 1000
NEW_YORK = ZoneInfo("America/New_York")


def get_closes(data_client, symbol):
    """Daily closing prices, leaving out today's unfinished bar."""
    now = datetime.now(NEW_YORK)
    bars = data_client.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day,
        start=now - timedelta(days=200),
        feed=DataFeed.IEX,
        adjustment=Adjustment.ALL,
    )).data.get(symbol, [])
    return [b.close for b in bars
            if b.timestamp.astimezone(NEW_YORK).date() < now.date()]


def place_order(trading, symbol, signal):
    open_orders = trading.get_orders(GetOrdersRequest(
        status=QueryOrderStatus.OPEN, symbols=[symbol]))
    if open_orders:
        return "An order is already open, so nothing was sent."

    owned = any(p.symbol == symbol for p in trading.get_all_positions())
    if signal == "BUY" and not owned:
        trading.submit_order(MarketOrderRequest(
            symbol=symbol, notional=DOLLARS_PER_TRADE,
            side=OrderSide.BUY, time_in_force=TimeInForce.DAY))
        return f"Paper BUY sent: ${DOLLARS_PER_TRADE} of {symbol}"
    if signal == "SELL" and owned:
        trading.close_position(symbol)
        return f"Paper SELL sent: all {symbol}"
    return "No trade needed."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol", type=str.upper)
    parser.add_argument("--trade", action="store_true")
    args = parser.parse_args()

    load_dotenv()
    key, secret = os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY")
    if not key or not secret:
        parser.exit(1, "Add your Alpaca paper keys to a .env file first.\n")

    closes = get_closes(StockHistoricalDataClient(key, secret), args.symbol)
    if len(closes) <= SLOW:
        parser.exit(1, f"Not enough price history for {args.symbol}.\n")

    signal = get_signals(closes)[-1]
    print(f"{args.symbol}: last close ${closes[-1]:.2f}, signal {signal}")
    if args.trade:
        # paper=True means this can only ever use fake money.
        trading = TradingClient(key, secret, paper=True)
        print(place_order(trading, args.symbol, signal))


if __name__ == "__main__":
    main()
