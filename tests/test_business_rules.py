import json

from operations_agent import tools
from operations_agent.tools import register_order


def place_order(config, items):
    response = register_order(config, "Ana", items)
    return json.loads(response)


def test_maximum_quantity_per_item(config):
    # Arrange
    custom_config = config.model_copy(
        update={"max_quantity_per_item": 10}
    )

    # Act
    accepted = place_order(
        custom_config,
        [{"product_id": "cuaderno-a4", "quantity": 10}],
    )
    rejected = place_order(
        custom_config,
        [{"product_id": "cuaderno-a4", "quantity": 11}],
    )

    # Assert
    assert accepted["ok"] is True
    assert "error" in rejected
    assert len(tools.ORDERS) == 1


def test_minimum_order_amount(config):
    # Arrange
    custom_config = config.model_copy(
        update={"minimum_order_amount": 9.00}
    )

    # Act
    accepted = place_order(
        custom_config,
        [{"product_id": "cuaderno-a4", "quantity": 2}],
    )
    rejected = place_order(
        custom_config,
        [{"product_id": "cuaderno-a4", "quantity": 1}],
    )

    # Assert
    assert accepted["ok"] is True
    assert accepted["total"] == 9.00
    assert "error" in rejected
    assert len(tools.ORDERS) == 1


def test_maximum_distinct_products(config):
    # Arrange
    custom_config = config.model_copy(
        update={"max_distinct_products": 2}
    )
    two_products = [
        {"product_id": "cuaderno-a4", "quantity": 1},
        {"product_id": "resma-papel", "quantity": 1},
    ]
    three_products = [
        *two_products,
        {"product_id": "boligrafos-caja", "quantity": 1},
    ]

    # Act
    accepted = place_order(custom_config, two_products)
    rejected = place_order(custom_config, three_products)

    # Assert
    assert accepted["ok"] is True
    assert "error" in rejected
    assert len(tools.ORDERS) == 1


def test_maximum_order_amount(config):
    # Arrange
    custom_config = config.model_copy(
        update={"maximum_order_amount": 24.00}
    )
    three_resmas = [
        {"product_id": "resma-papel", "quantity": 3},
    ]
    three_resmas_and_cuaderno = [
        *three_resmas,
        {"product_id": "cuaderno-a4", "quantity": 1},
    ]

    # Act
    accepted = place_order(custom_config, three_resmas)
    rejected = place_order(custom_config, three_resmas_and_cuaderno)

    # Assert
    assert accepted["ok"] is True
    assert accepted["total"] == 24.00
    assert "error" in rejected
    assert len(tools.ORDERS) == 1


def test_configurable_distinct_product_limit(config):
    # Arrange
    three_products = [
        {"product_id": "cuaderno-a4", "quantity": 1},
        {"product_id": "resma-papel", "quantity": 1},
        {"product_id": "boligrafos-caja", "quantity": 1},
    ]
    limit_three = config.model_copy(
        update={"max_distinct_products": 3}
    )
    limit_two = config.model_copy(
        update={"max_distinct_products": 2}
    )

    # Act
    accepted = place_order(limit_three, three_products)
    rejected = place_order(limit_two, three_products)

    # Assert
    assert accepted["ok"] is True
    assert "error" in rejected
    assert len(tools.ORDERS) == 1


def test_rejected_order_does_not_change_order_state(config):
    # Arrange
    custom_config = config.model_copy(
        update={"max_quantity_per_item": 10}
    )

    # Act
    result = place_order(
        custom_config,
        [{"product_id": "cuaderno-a4", "quantity": 11}],
    )

    # Assert
    assert "error" in result
    assert tools.ORDERS == []
