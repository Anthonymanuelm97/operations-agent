import pytest

from operations_agent import tools
from operations_agent.config import Settings


@pytest.fixture
def config():
    """Provide test settings without reading the .env file."""
    return Settings(
        groq_api_key="test-only",
        _env_file=None,
        minimum_order_amount=5,
    )


@pytest.fixture(autouse=True)
def clean_orders():
    """Ensure each test starts and ends with an empty order list."""
    tools.ORDERS.clear()
    yield
    tools.ORDERS.clear()