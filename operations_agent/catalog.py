from operations_agent.models import Product


CATALOG: dict[str, Product] = {
    "cuaderno-a4": Product(id="cuaderno-a4", name="Cuaderno A4", price=4.5, available=True),
    "boligrafos-caja": Product(
        id="boligrafos-caja",
        name="Caja de bolígrafos",
        price=6.0,
        available=True,
    ),
    "resma-papel": Product(id="resma-papel", name="Resma de papel", price=8.0, available=True),
    "organizador-escritorio": Product(
        id="organizador-escritorio",
        name="Organizador de escritorio",
        price=12.0,
        available=False,
    ),
}
