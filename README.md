# Binance Futures Signal Engine — v0.1

A signals-only USDⓈ-M Futures scanner. It uses public Binance market data and optional Telegram alerts. It has **no order placement, account, withdrawal, or trading-key integration**.

## Included
- REST candle backfill for 5m, 15m, and 1h.
- Binance USDⓈ-M combined market WebSocket kline streams.
- EMA, RSI, MACD histogram, ATR, and relative-volume calculations.
- Long/Short scoring and ATR-based stop/target proposal.
- Position sizing from a configured USD risk budget.
- Optional Telegram alerts and FastAPI health/market/signal endpoints.
- Render Blueprint for Frankfurt.

## Important limitations — not ready for live trading
This is an engineering MVP, **not a validated profitable strategy or financial advice**. The strategy requires at least 200 closed hourly candles before it can emit signals. Backtesting and paper trading are required before acting on alerts. Funding, fees, spread, slippage, liquidation distance, exchange filters, and market-regime filters are not yet modelled.

Risk controls currently use configured reference equity of $1,000 and a 0.5% per-signal risk budget ($5). Daily/weekly loss counters and manually open position counts are in-memory placeholders; they are not connected to an exchange account and reset on restart. Do not treat these as account-level enforcement. 50x is a hard configuration ceiling, **not a recommendation**; default leverage reference is 3x.

## Local run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Endpoints: `/health`, `/api/v1/market/status`, `/api/v1/signals/latest`.

## Telegram
Create a bot with BotFather, obtain its token and chat ID, then set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as Render environment variables. Never commit `.env` or tokens.

## Render
Create a new Render Web Service from this repository, or use the included `render.yaml` Blueprint. Select Frankfurt. Set Telegram secrets in Render Environment settings. The service needs to run continuously for its WebSocket stream; a sleeping/free instance is unsuitable for reliable continuous scanning.

## Safety
- Signals only. No private Binance API key is used.
- Never add order/trading permissions without separate explicit review.
- Stop orders are not guaranteed to execute at their trigger price during gaps or fast markets.
