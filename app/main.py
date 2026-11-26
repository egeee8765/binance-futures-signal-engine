import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.market_data import BinanceMarketData
from app.strategy import build_signal
from app.telegram import send_signal
from app.models import Health

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
market = BinanceMarketData()
last_sent = {}

async def scan_loop():
    while True:
        try:
            for symbol in settings.symbol_list:
                candles = {tf: market.get_candles(symbol, tf) for tf in ("5m", "15m", "1h")}
                signal = build_signal(symbol, candles)
                if signal:
                    closed = [x for x in candles["5m"] if x["closed"]]
                    if not closed:
                        continue
                    key = (signal.side, closed[-1]["open_time"])
                    if last_sent.get(symbol) != key:
                        await send_signal(signal)
                        last_sent[symbol] = key
                        log.info("Signal %s %s score=%s", symbol, signal.side, signal.score)
        except Exception:
            log.exception("Signal scan failed")
        await asyncio.sleep(settings.scan_interval_seconds)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await market.seed()
    ws_task = asyncio.create_task(market.run())
    scan_task = asyncio.create_task(scan_loop())
    yield
    ws_task.cancel()
    scan_task.cancel()
    await asyncio.gather(ws_task, scan_task, return_exceptions=True)

app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

@app.get("/health", response_model=Health)
async def health():
    return Health(status="ok" if market.connected else "starting", service=settings.app_name, mode="signals-only")

@app.get("/api/v1/market/status")
async def market_status():
    return {"connected": market.connected, "last_event_ms": market.last_event_ms, "symbols": settings.symbol_list}

@app.get("/api/v1/signals/latest")
async def latest_signals():
    result = []
    for symbol in settings.symbol_list:
        data = {tf: market.get_candles(symbol, tf) for tf in ("5m", "15m", "1h")}
        signal = build_signal(symbol, data)
        if signal:
            result.append(signal.model_dump(mode="json"))
    return {"count": len(result), "signals": result, "execution_enabled": False}
