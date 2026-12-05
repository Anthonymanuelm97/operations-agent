import json

from operations_agent import tools
from operations_agent.config import Settings


def cfg(**extra):
    return Settings(
        groq_api_key="test-only",
        _env_file=None,
        minimum_order_amount=0,
        **extra
    )


def place_order(config, *items):
    data = [
        {"product_id": product_id, "quantity": quantity}
        for product_id, quantity in items
    ]

    return json.loads(
        tools.register_order(config, "Ana", data)
    )


# Rule A - Case 1: Above the limit
assert "error" in place_order(
    cfg(max_distinct_products=2),
    ("cuaderno-a4", 1),
    ("boligrafos-caja", 1),
    ("resma-papel", 1)
)
print("Case 1 passed")


# Rule A - Case 2: Exactly at the limit
assert place_order(
    cfg(max_distinct_products=2),
    ("cuaderno-a4", 1),
    ("boligrafos-caja", 1)
)["ok"] is True
print("Case 2 passed")


# Rule A - Case 3: Below the limit
assert place_order(
    cfg(max_distinct_products=2),
    ("cuaderno-a4", 1)
)["ok"] is True
print("Case 3 passed")


# Rule B - Case 4: Above the limit
assert "error" in place_order(
    cfg(maximum_order_amount=20),
    ("resma-papel", 3)
)
print("Case 4 passed")


# Rule B - Case 5: Exactly at the limit
assert place_order(
    cfg(maximum_order_amount=20),
    ("boligrafos-caja", 2),
    ("resma-papel", 1)
)["ok"] is True
print("Case 5 passed")


# Rule B - Case 6: Below the limit
assert place_order(
    cfg(maximum_order_amount=20),
    ("cuaderno-a4", 1)
)["ok"] is True
print("Case 6 passed")


# Accumulated quantity - Below the limit
before = len(tools.ORDERS)
assert place_order(
    cfg(max_quantity_per_item=5),
    ("cuaderno-a4", 2),
    ("cuaderno-a4", 2)
)["ok"] is True
assert len(tools.ORDERS) == before + 1
print("Accumulated quantity below the limit passed")


# Accumulated quantity - Exactly at the limit
before = len(tools.ORDERS)
assert place_order(
    cfg(max_quantity_per_item=5),
    ("cuaderno-a4", 2),
    ("cuaderno-a4", 3)
)["ok"] is True
assert len(tools.ORDERS) == before + 1
print("Accumulated quantity at the limit passed")


# Accumulated quantity - Above the limit
before = len(tools.ORDERS)
assert "error" in place_order(
    cfg(max_quantity_per_item=5),
    ("cuaderno-a4", 3),
    ("cuaderno-a4", 3)
)
assert len(tools.ORDERS) == before
print("Accumulated quantity above the limit passed")


print("All business rules passed.")
print("Total registered orders:", len(tools.ORDERS))