import json

import pytest

from operations_agent import tools
from operations_agent.tools import lookup_product, register_order


def place_order(config, customer, product_id, quantity):
    response = register_order(
        config,
        customer,
        [{"product_id": product_id, "quantity": quantity}],
    )
    return json.loads(response)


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


def test_order_with_two_different_products_has_correct_total(config):
    # Arrange
    items = [
        {"product_id": "cuaderno-a4", "quantity": 2},
        {"product_id": "resma-papel", "quantity": 1},
    ]

    # Act
    result = json.loads(
        register_order(config, "Ana", items)
    )

    # Assert
    assert result["ok"] is True
    assert result["total"] == 17.0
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


@pytest.mark.parametrize(
    "customer, product_id, quantity",
    [
        ("Ana", "cuaderno-a4", 0),
        ("Ana", "cuaderno-a4", -5),
        ("Ana", "cuaderno-a4", "tres"),
        ("Ana", "cuaderno-a4", 2.5),
        ("Ana", "cuaderno-a4", 1000000),
        ("Ana", "cuaderno-a4", 1),
        ("Ana", "lapiz-hb", 1),
        ("Ana", "organizador-escritorio", 1),
        ("", "cuaderno-a4", 2),
        ("a" * 81, "cuaderno-a4", 2),
    ],
)
def test_invalid_order_returns_error_and_does_not_register(
    config, customer, product_id, quantity
):
    # Arrange
    expected_error_key = "error"

    # Act
    result = place_order(config, customer, product_id, quantity)

    # Assert
    assert expected_error_key in result
    assert tools.ORDERS == []


def test_quantity_limit_boundary(config):
    # Arrange
    maximum = 20

    # Act
    accepted = place_order(
        config, "Ana", "cuaderno-a4", maximum
    )

    rejected = place_order(
        config, "Ana", "cuaderno-a4", maximum + 1
    )

    # Assert
    assert accepted["ok"] is True
    assert "error" in rejected
    assert len(tools.ORDERS) == 1

@pytest.mark.parametrize(
    "name, expected",
    [
        ("cuaderno", "Cuaderno A4"),
        (" CUADERNO ", "Cuaderno A4"),
        ("unicornio", None),
        ("", None),
    ],
)
def test_lookup_product(name, expected):
    # Act
    result = json.loads(lookup_product(name))

    # Assert
    if expected is None:
        assert "error" in result
    else:
        assert result["name"] == expected