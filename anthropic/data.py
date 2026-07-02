"""
data.py
-------
Fake e-commerce data for the demo. In a real system this would be a
database query (Postgres, a REST call to an orders service, etc.) — the
point of the demo is that the AGENT doesn't care how the data is fetched,
only that a tool exists which returns it.
"""

from datetime import date

TODAY = date(2026, 7, 2)

ORDERS = {
    "1001": {
        "order_id": "1001",
        "customer": "Priya Nair",
        "item": "Wireless earbuds",
        "price_usd": 59.00,
        "order_date": date(2026, 6, 22),   # 10 days ago
        "delivery_status": "lost_in_transit",
    },
    "2002": {
        "order_id": "2002",
        "customer": "Marcus Lee",
        "item": "Gaming laptop",
        "price_usd": 850.00,
        "order_date": date(2026, 5, 18),   # 45 days ago
        "delivery_status": "delivered",
    },
    "3003": {
        "order_id": "3003",
        "customer": "Ana Torres",
        "item": "USB-C charging cable",
        "price_usd": 12.00,
        "order_date": date(2026, 6, 28),   # 4 days ago
        "delivery_status": "delivered",
    },
}

KNOWLEDGE_BASE = {
    "password reset": (
        "To reset your password: go to Account > Security > Reset Password. "
        "A reset link is emailed within 5 minutes. Links expire after 1 hour."
    ),
    "return policy": (
        "Items can be refunded within 30 days of the order date if delivered, "
        "or immediately if lost/damaged in transit. Refunds go to the original "
        "payment method within 5-7 business days."
    ),
    "shipping times": (
        "Standard shipping takes 3-7 business days. Express shipping takes 1-2 "
        "business days. Delays are most common during holiday periods."
    ),
}
