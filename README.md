# Momentum Trading Bot

A Python bot that looks for momentum in a stock and trades it with paper (fake) money on Alpaca.

Rebuilt with AI assistance from an earlier version of my own project.

## Strategy

- **Buy** when the 9-day average crosses above the 21-day average and RSI is under 70
- **Sell** when the 9-day average crosses back below the 21-day average

RSI measures how fast a price has been rising or falling. Over 70 often means it has risen too fast, so the bot skips those buys.

## Files

- `strategy.py`: the averages, RSI, and buy/sell rules
- `backtest.py`: tests the rules on past prices
- `bot.py`: checks a stock and places paper trades
- `test_strategy.py`: automatic tests

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your Alpaca **paper** keys to `.env`. Git ignores that file, so your keys stay private.

## Usage

```bash
python3 test_strategy.py          # run the tests
python3 backtest.py prices.csv    # needs a CSV with a "close" column
python3 bot.py AAPL               # show today's signal, no order
python3 bot.py AAPL --trade       # place a paper order
```

The bot checks once each time you run it.

## Limits

- The backtest ignores fees and slippage
- Good past results do not predict future results
- This is a learning project, not financial advice
