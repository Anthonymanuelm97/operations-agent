from operations_agent.config import load_settings
from operations_agent.tools import ORDERS, register_order


config = load_settings()

# Claim 1: Zero quantity returns an error
print(register_order(config, "Ana", [
    {"product_id": "cuaderno-a4", "quantity": 0}
]))

# Claim 2: Invalid orders do not modify ORDERS
print(len(ORDERS))

# Claim 3: Maximum quantity comes from settings
print(register_order(config, "Ana", [
    {"product_id": "cuaderno-a4", "quantity": 3}
]))