"""Fake backend shared by every lab. Complete: nothing to do here."""

REFUND_LIMIT = 100.0

CUSTOMERS = {
    "ana@example.com": {"customer_id": "C1", "name": "Ana", "tier": "gold"},
    "ben@example.com": {"customer_id": "C2", "name": "Ben", "tier": "basic"},
}

# The extra fields imitate a noisy real API. Lab 7 trims them.
ORDERS = {
    "A100": {
        "order_id": "A100", "customer_id": "C1", "status": "delivered",
        "total": 40.0, "warehouse": "W7", "carrier_code": "X-22", "audit": ["ok"] * 20,
    },
    "A200": {
        "order_id": "A200", "customer_id": "C1", "status": "delivered",
        "total": 250.0, "warehouse": "W2", "carrier_code": "X-10", "audit": ["ok"] * 20,
    },
    "B300": {
        "order_id": "B300", "customer_id": "C2", "status": "refunded",
        "total": 75.0, "warehouse": "W7", "carrier_code": "X-22", "audit": ["ok"] * 20,
    },
}

REFUND_POLICY = (
    "Refunds are allowed for delivered orders, up to the order total. "
    f"Refunds above {REFUND_LIMIT:.0f} need a human. An order is refunded once."
)
