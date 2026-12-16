import json

from operations_agent.tools import ORDERS, register_order

def test_order_numbering_starts_at_one(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 2}
    ]

    # Act
    first_order = json.loads(
        register_order(config, "Ana", items)
    )

    second_order = json.loads(
        register_order(config, "Carlos", items)
    )

    # Assert
    assert first_order["order"] == 1
    assert second_order["order"] == 2


def test_order_total_preserves_decimals(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 3}
    ]

    # Act
    result = json.loads(
        register_order(config, "Ana", items)
    )

    # Assert
    assert result["ok"] is True
    assert result["total"] == 13.5

def test_order_with_unknown_product_is_rejected(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 2},
        {"product_id": "unknown-product", "quantity": 1},
    ]

    # Act
    result = json.loads(
        register_order(config, "Ana", items)
    )

    # Assert
    assert "error" in result
    assert len(ORDERS) == 0

def test_repeated_products_count_as_one_distinct_product(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 1},
        {"product_id": "cuaderno-a4", "quantity": 1},
        {"product_id": "cuaderno-a4", "quantity": 1},
        {"product_id": "cuaderno-a4", "quantity": 1},
    ]

    # Act
    result = json.loads(
        register_order(config, "Ana", items)
    )

    # Assert
    assert result["ok"] is True
    assert result["total"] == 18.0
    assert len(ORDERS) == 1

def test_registered_order_stores_correct_total(config):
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
    assert len(ORDERS) == 1
    assert ORDERS[0].total == 9.0
    