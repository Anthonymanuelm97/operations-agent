import json

from operations_agent import tools
from operations_agent.agent import Agent
from tests.fakes import FakeClient, text, tool_call


def test_direct_text_response(config):
    # Arrange
    client = FakeClient(text("Hola, ¿en qué puedo ayudarte?"))
    agent = Agent(config, client=client)

    # Act
    response = agent.respond("Hola")

    # Assert
    assert response == "Hola, ¿en qué puedo ayudarte?"
    assert not [
        message
        for message in agent.conversation_history
        if message["role"] == "tool"
    ]
    assert client.calls == 1
    assert tools.ORDERS == []


def test_valid_tool_execution(config):
    # Arrange
    client = FakeClient(
        tool_call(
            "register_order",
            {
                "customer": "Ana",
                "items": [
                    {"product_id": "cuaderno-a4", "quantity": 2}
                ],
            },
        ),
        text("Tu pedido fue registrado."),
    )
    agent = Agent(config, client=client)

    # Act
    response = agent.respond("Quiero dos cuadernos")

    # Assert
    assert len(tools.ORDERS) == 1
    order = tools.ORDERS[0]
    assert order.customer == "Ana"
    assert len(order.items) == 1
    assert order.items[0].product_id == "cuaderno-a4"
    assert order.items[0].quantity == 2

    tool_response = next(
        message["content"]
        for message in agent.conversation_history
        if message["role"] == "tool"
    )
    result = json.loads(tool_response)
    assert result["ok"] is True
    assert result["total"] == 9.0
    assert response == "Tu pedido fue registrado."
    assert client.calls == 2


def test_invalid_json_arguments(config):
    # Arrange
    client = FakeClient(
        tool_call("register_order", "{malformed-json"),
        text("No pude procesar el pedido."),
    )
    agent = Agent(config, client=client)

    # Act
    response = agent.respond("Registra este pedido")

    # Assert
    tool_response = next(
        message["content"]
        for message in agent.conversation_history
        if message["role"] == "tool"
    )
    result = json.loads(tool_response)
    assert "error" in result
    assert "Invalid JSON arguments" in result["error"]
    assert tools.ORDERS == []
    assert response == "No pude procesar el pedido."
    assert client.calls == 2


def test_unknown_tool(config):
    # Arrange
    client = FakeClient(
        tool_call("nonexistent_tool", {}),
        text("No pude completar la operación."),
    )
    agent = Agent(config, client=client)

    # Act
    response = agent.respond("Usa una herramienta desconocida")

    # Assert
    tool_response = next(
        message["content"]
        for message in agent.conversation_history
        if message["role"] == "tool"
    )
    result = json.loads(tool_response)
    assert "error" in result
    assert "Unknown tool" in result["error"]
    assert tools.ORDERS == []
    assert response == "No pude completar la operación."
    assert client.calls == 2
