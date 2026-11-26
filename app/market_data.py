import asyncio
import json
import logging
import time
from collections import defaultdict, deque
import httpx
import websockets
from app.config import settings

log = logging.getLogger(__name__)

class BinanceMarketData:
    """Public USD-M Futures market data only; no API key or order endpoints."""
    def __init__(self):
        self.candles = defaultdict(lambda: defaultdict(lambda: deque(maxlen=500)))
        self.last_event_ms = None
        self.connected = False

    async def seed(self):
        async with httpx.AsyncClient(timeout=15) as client:
            for symbol in settings.symbol_list:
                for interval in ("5m", "15m", "1h"):
                    url = f"{settings.binance_rest_base}/fapi/v1/klines"
                    response = await client.get(url, params={"symbol": symbol, "interval": interval, "limit": 250})
                    response.raise_for_status()
                    now_ms = int(time.time() * 1000)
                    for k in response.json():
                        self.candles[symbol][interval].append({
                            "open_time": int(k[0]), "open": float(k[1]), "high": float(k[2]),
                            "low": float(k[3]), "close": float(k[4]), "volume": float(k[5]),
                            "close_time": int(k[6]), "closed": int(k[6]) < now_ms
                        })
        log.info("Seeded historical candles for %d symbols", len(settings.symbol_list))

    def streams_url(self):
        streams = "/".join(f"{symbol.lower()}@kline_{tf}" for symbol in settings.symbol_list for tf in ("5m", "15m", "1h"))
        return f"{settings.binance_ws_base}?streams={streams}"

    async def run(self):
        while True:
            try:
                async with websockets.connect(self.streams_url(), ping_interval=20, ping_timeout=20) as ws:
                    self.connected = True
                    log.info("Connected to Binance Futures market stream")
                    async for raw in ws:
                        msg = json.loads(raw)
                        data = msg.get("data", {})
                        k = data.get("k")
                        if not k:
                            continue
                        symbol, interval = k["s"], k["i"]
                        candle = {
                            "open_time": int(k["t"]), "open": float(k["o"]), "high": float(k["h"]),
                            "low": float(k["l"]), "close": float(k["c"]), "volume": float(k["v"]),
                            "close_time": int(k["T"]), "closed": bool(k["x"])
                        }
                        bucket = self.candles[symbol][interval]
                        if bucket and bucket[-1]["open_time"] == candle["open_time"]:
                            bucket[-1] = candle
                        else:
                            bucket.append(candle)
                        self.last_event_ms = int(data.get("E", 0))
                    self.connected = False
            except asyncio.CancelledError:
                raise
            except Exception:
                self.connected = False
                log.exception("Market stream disconnected; retrying in 5 seconds")
                await asyncio.sleep(5)

    def get_candles(self, symbol, interval):
        return list(self.candles[symbol][interval])
