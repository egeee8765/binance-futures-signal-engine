from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "Futures Signal Engine"
    symbols: str = "BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT,XRPUSDT,DOGEUSDT,LINKUSDT,ADAUSDT,AVAXUSDT,SUIUSDT"
    initial_equity_usd: float = 1000.0
    risk_per_trade_pct: float = 0.5
    daily_loss_limit_pct: float = 2.0
    weekly_loss_limit_pct: float = 5.0
    max_open_positions: int = 2
    max_leverage: int = 50
    default_leverage: int = 3
    signal_score_threshold: int = 75
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    scan_interval_seconds: int = 60
    binance_rest_base: str = "https://fapi.binance.com"
    binance_ws_base: str = "wss://fstream.binance.com/stream"

    @property
    def symbol_list(self):
        return [s.strip().upper() for s in self.symbols.split(",") if s.strip()]

settings = Settings()
