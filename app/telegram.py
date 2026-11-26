import httpx
from app.config import settings

async def send_signal(signal):
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        return False
    message = (
        f"📡 {signal.side} | {signal.symbol} | {signal.strategy}\n"
        f"Score: {signal.score}/100\nEntry: {signal.entry:.6g}\n"
        f"Stop: {signal.stop_loss:.6g}\nTP1: {signal.take_profit_1:.6g}\n"
        f"Risk: ${signal.risk_usd:.2f} | Notional: ${signal.quantity_notional_usd:.2f}\n"
        f"Leverage reference: {signal.leverage_reference}x\n"
        f"Reason: {'; '.join(signal.rationale)}\n"
        "Manual execution only. Analytical alert, not a guaranteed trade."
    )
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(
            f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
            json={"chat_id": settings.telegram_chat_id, "text": message}
        )
        response.raise_for_status()
    return True
