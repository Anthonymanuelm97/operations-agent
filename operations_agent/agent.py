import json

from operations_agent.config import Settings
from operations_agent.tools import lookup_product, register_order


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_product",
            "description": (
                "Search for products in the catalog by name. Use this tool when "
                "the customer asks to find or identify an available or unavailable "
                "product."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Product name or partial name to search for.",
                    },
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "register_order",
            "description": (
                "Register a customer's order. Use this tool only after the customer "
                "confirms the order."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer": {
                        "type": "string",
                        "description": "Customer name.",
                    },
                    "items": {
                        "type": "array",
                        "description": "Products and quantities included in the order.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {
                                    "type": "string",
                                    "description": "Catalog identifier of the product.",
                                },
                                "quantity": {
                                    "type": "integer",
                                    "description": "Number of units to order.",
                                },
                            },
                            "required": ["product_id", "quantity"],
                        },
                    },
                },
                "required": ["customer", "items"],
            },
        },
    },
]


def execute_tool(config: Settings, name: str, arguments: dict) -> str:
    if not isinstance(arguments, dict):
        return json.dumps(
            {"error": f"Invalid arguments for tool '{name}': expected an object."}
        )

    try:
        if name == "lookup_product":
            return lookup_product(**arguments)
        if name == "register_order":
            return register_order(config, **arguments)
        return json.dumps({"error": f"Unknown tool: {name}."})
    except TypeError as exc:
        return json.dumps(
            {"error": f"Invalid arguments for tool '{name}': {exc}"}
        )
