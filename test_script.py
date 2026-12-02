from operations_agent.config import load_settings
from operations_agent.tools import ORDERS, register_order


config = load_settings()

print(register_order(
    config,
    "Ana",
    [{"product_id": "cuaderno-a4", "quantity": 2}]
))

print(len(ORDERS))

print(register_order(
    config,
    "Ana",
    [{"product_id": "cuaderno-a4", "quantity": 0}]
))

print(len(ORDERS))