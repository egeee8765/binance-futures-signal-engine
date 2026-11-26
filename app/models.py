from pydantic import BaseModel
from typing import Literal
from datetime import datetime

class Signal(BaseModel):
    symbol: str
    side: Literal["LONG", "SHORT"]
    strategy: Literal["SCALPING", "DAY_TRADING"]
    score: int
    entry: float
    stop_loss: float
    take_profit_1: float
    risk_reward: float
    quantity_notional_usd: float
    margin_estimate_usd: float
    risk_usd: float
    leverage_reference: int
    created_at: datetime
    rationale: list[str]
    invalidation: str
    status: Literal["ACTIVE", "STALE", "INVALID"] = "ACTIVE"

class Health(BaseModel):
    status: str
    service: str
    mode: str
    execution_enabled: bool = False
