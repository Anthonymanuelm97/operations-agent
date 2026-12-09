import json

from operations_agent import tools
from operations_agent.tools import register_order


def test_valid_order_is_registered(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 2}
    ]

    # Act
    result = json.loads(
        register_order(config, "Ana", items)
    )

    # Assert
    assert result["ok"] is True
    assert result["total"] == 9.0
    assert len(tools.ORDERS) == 1


def test_order_is_saved(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 2}
    ]

    # Act
    register_order(config, "Ana", items)

    # Assert
    assert len(tools.ORDERS) == 1
    assert tools.ORDERS[0].customer == "Ana"