from app.risk import RiskManager

def test_risk_budget_is_five_usd():
    rm = RiskManager(equity=1000)
    assert rm.risk_budget() == 5

def test_leverage_hard_cap():
    rm = RiskManager(equity=1000, max_leverage=50)
    try:
        rm.size_position(100, 99, 51)
    except ValueError:
        return
    assert False, "51x must be rejected"

def test_daily_limit_blocks_new_risk():
    rm = RiskManager(equity=1000)
    rm.realized_daily_loss = 20
    assert rm.risk_budget() == 0
