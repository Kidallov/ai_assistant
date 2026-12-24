from app.settings import settings


def read_subscription():
    return {
        "plan": "Pro",
        "status": "active",
        "billing_id": settings.billing_id,
    }


def read_payment(billing_id):
    if billing_id != settings.billing_id:
        return "Аккаунт не найден"

    return [
        {"date": "2026-11-15", "amount": 1490, "status": "paid"},
        {"date": "2026-10-15", "amount": 1490, "status": "paid"},
    ]
