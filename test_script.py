from operations_agent.agent import TOOLS, execute_tool
from operations_agent.config import load_settings
from operations_agent import tools


config = load_settings()

# Verify tool names
print([tool["function"]["name"] for tool in TOOLS])

# Verify that the functions exist
print([
    hasattr(tools, tool["function"]["name"])
    for tool in TOOLS
])

# Valid product lookup
print(execute_tool(config, "lookup_product", {
    "name": "cuaderno"
}))

# Valid order registration
print(execute_tool(config, "register_order", {
    "customer": "Ana",
    "items": [
        {"product_id": "cuaderno-a4", "quantity": 2}
    ]
}))

# Unknown tool
print(execute_tool(config, "delete_everything", {}))

# Unexpected argument
print(execute_tool(config, "lookup_product", {
    "product": "cuaderno"
}))

# Missing required argument
print(execute_tool(config, "register_order", {
    "customer": "Ana"
}))

# Invalid argument structure
print(execute_tool(config, "register_order", [1, 2]))

# Verify application state
print("Total registered orders:", len(tools.ORDERS))