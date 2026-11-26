class RiskManager:
    def __init__(self, equity=1000.0, risk_pct=0.5, daily_limit_pct=2.0, weekly_limit_pct=5.0, max_positions=2, max_leverage=50):
        self.equity = equity
        self.risk_pct = risk_pct
        self.daily_limit = equity * daily_limit_pct / 100
        self.weekly_limit = equity * weekly_limit_pct / 100
        self.max_positions = max_positions
        self.max_leverage = max_leverage
        self.realized_daily_loss = 0.0
        self.realized_weekly_loss = 0.0
        self.open_manual_positions = 0

    def risk_budget(self):
        if self.realized_daily_loss >= self.daily_limit or self.realized_weekly_loss >= self.weekly_limit:
            return 0.0
        if self.open_manual_positions >= self.max_positions:
            return 0.0
        return min(self.equity * self.risk_pct / 100, self.daily_limit-self.realized_daily_loss, self.weekly_limit-self.realized_weekly_loss)

    def size_position(self, entry, stop, leverage):
        if leverage < 1 or leverage > self.max_leverage:
            raise ValueError(f"Leverage must be between 1x and {self.max_leverage}x")
        distance = abs(entry-stop)
        if entry <= 0 or stop <= 0 or distance <= 0:
            raise ValueError("Entry and stop must be positive and different")
        risk = self.risk_budget()
        if risk <= 0:
            return {"allowed": False, "reason": "Risk limit or open-position limit reached"}
        notional = risk / (distance / entry)
        margin = notional / leverage
        if margin > self.equity:
            return {"allowed": False, "reason": "Required margin exceeds equity"}
        return {"allowed": True, "risk_usd": round(risk, 2), "notional_usd": round(notional, 2), "margin_usd": round(margin, 2), "leverage": leverage}
