import json

from pydantic import ValidationError

from operations_agent.catalog import CATALOG
from operations_agent.config import Settings
from operations_agent.models import Order, RegisteredOrder


ORDERS: list[RegisteredOrder] = []


def _result(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False)


def _error(message: str) -> str:
    return _result({"error": message})


def lookup_product(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        return _error("Product name must be a non-empty string.")

    normalized_name = name.strip().lower()
    for product in CATALOG.values():
        if normalized_name in product.name.strip().lower():
            return _result(product.model_dump())

    return _error(
        f"Product not found: {name.strip()}. Please search for another product."
    )


def register_order(config: Settings, customer: str, items: list[dict]) -> str:
    try:
        order = Order.model_validate({"customer": customer, "items": items})
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error['loc']) or 'order'}: {error['msg']}"
            for error in exc.errors()
        )
        return _error(f"Invalid order: {details}")

    distinct_product_ids = {item.product_id for item in order.items}
    if len(distinct_product_ids) > config.max_distinct_products:
        return _error(
            f"Order exceeds the maximum of {config.max_distinct_products} "
            "distinct products."
        )

    accumulated_quantities: dict[str, int] = {}
    for item in order.items:
        accumulated_quantities[item.product_id] = (
            accumulated_quantities.get(item.product_id, 0) + item.quantity
        )

    total = 0.0
    for item in order.items:
        product = CATALOG.get(item.product_id)
        if product is None:
            return _error(f"Unknown product: {item.product_id}.")
        if not product.available:
            return _error(f"Product is unavailable: {item.product_id}.")
        if accumulated_quantities[item.product_id] > config.max_quantity_per_item:
            return _error(
                f"Quantity for {item.product_id} exceeds the per-item limit "
                f"of {config.max_quantity_per_item}."
            )
        total += product.price * item.quantity

    if total < config.minimum_order_amount:
        return _error(
            f"Order total {total} is below the minimum of "
            f"{config.minimum_order_amount}."
        )

    if total > config.maximum_order_amount:
        return _error(
            f"Order total {total} exceeds the maximum of "
            f"{config.maximum_order_amount}."
        )

    registered_order = RegisteredOrder(
        customer=order.customer,
        items=order.items,
        total=total,
    )
    ORDERS.append(registered_order)
    return _result({"ok": True, "order": len(ORDERS), "total": total})

