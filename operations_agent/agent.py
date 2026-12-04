import json
from typing import Any

from groq import Groq

from operations_agent.config import Settings
from operations_agent.tools import lookup_product, register_order


SYSTEM_PROMPT = """You are a friendly, professional operations assistant for Suministros Norte.
Communicate clearly with customers in their language. Use the available tools as
the authoritative source for product information, prices, availability, business
rules, and order outcomes. Never fabricate or infer these details, including
business limits, currencies, commercial policies, departments, or special order
procedures.

Never register an order before the customer explicitly confirms it. Once the
customer explicitly confirms an order, call register_order with the original
confirmed order details exactly as given, even if a quantity seems invalid or
excessive. Do not reject or validate orders independently, change confirmed
quantities, or split orders; let the Python tool apply business rules. Explain
any validation error using the actual tool result. Never claim that an order was
registered unless the registration tool confirms success."""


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


class Agent:
    def __init__(self, config: Settings) -> None:
        self.config = config
        self.client = Groq(api_key=config.groq_api_key.get_secret_value())
        self.conversation_history: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def respond(self, message: str) -> str:
        self.conversation_history.append({"role": "user", "content": message})
        completion = self.client.chat.completions.create(
            model=self.config.model,
            messages=self.conversation_history,
            tools=TOOLS,
            tool_choice="auto",
        )
        assistant_message = completion.choices[0].message
        tool_calls = assistant_message.tool_calls

        if not tool_calls:
            response = assistant_message.content or ""
            self.conversation_history.append(
                {"role": "assistant", "content": response}
            )
            return response

        assistant_history_entry: dict[str, Any] = {
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in tool_calls
            ],
        }
        self.conversation_history.append(assistant_history_entry)

        for tool_call in tool_calls:
            name = tool_call.function.name
            try:
                arguments = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                result = json.dumps(
                    {"error": f"Invalid JSON arguments for tool '{name}'."}
                )
            else:
                result = execute_tool(self.config, name, arguments)

            self.conversation_history.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )
            print(f"[herramienta] {name} -> {result}")

        final_completion = self.client.chat.completions.create(
            model=self.config.model,
            messages=self.conversation_history,
        )
        final_message = final_completion.choices[0].message
        response = final_message.content or ""
        self.conversation_history.append(
            {"role": "assistant", "content": response}
        )
        return response
