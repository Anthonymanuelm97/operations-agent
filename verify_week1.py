"""English-project adaptation of the course verifier (Appendix A.9, pp. 43–45).

This is not the unmodified instructor script. Run: uv run verify_week1.py
The original 36 checks are retained, with English identifiers and paths.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

results: list[tuple[bool, str]] = []


def check(description: str, condition) -> None:
    try:
        ok = bool(condition() if callable(condition) else condition)
    except Exception as exc:
        ok = False
        description += f" (error: {type(exc).__name__}: {exc})"
    results.append((ok, description))
    print(("✓ " if ok else "✗ ") + description)


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT)
    return result.stdout.strip()


print("\n== Git and secrets ==")
check("Working on an f2/... branch", lambda: git("branch", "--show-current").startswith("f2/"))
check("At least 8 commits", lambda: int(git("rev-list", "--count", "HEAD") or 0) >= 8)
check(".env is ignored and not tracked", lambda: git("check-ignore", ".env") == ".env" and git("ls-files", ".env") == "")
check(".env.example exists", lambda: (ROOT / ".env.example").exists())
check("No Groq key prefix in tracked files", lambda: git("grep", "-n", "gsk" + "_") == "")

print("\n== Instructions, documentation and decisions ==")
instructions = ROOT / ".github" / "copilot-instructions.md"
check("Copilot instructions exist with at least 6 non-empty lines", lambda: instructions.exists() and len([line for line in instructions.read_text(encoding="utf-8").splitlines() if line.strip()]) >= 6)
architecture = ROOT / "docs" / "arquitectura.md"
check("docs/arquitectura.md contains a Mermaid diagram", lambda: architecture.exists() and "```mermaid" in architecture.read_text(encoding="utf-8"))
check("docs/decisions/ADR-001*.md exists", lambda: any((ROOT / "docs" / "decisions").glob("ADR-001*.md")))

print("\n== Configuration ==")
from operations_agent.config import Settings

key = os.environ.pop("GROQ_API_KEY", None)


def missing_key_fails() -> bool:
    try:
        Settings(_env_file=None)
    except Exception:
        return True
    return False


check("Configuration fails without GROQ_API_KEY", missing_key_fails)
if key:
    os.environ["GROQ_API_KEY"] = key


def example_key_count() -> int:
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    return len([line for line in lines if "=" in line and not line.strip().startswith("#")])


check(".env.example documents at least 6 variables", lambda: example_key_count() >= 6)

print("\n== Models (Pydantic) ==")
from pydantic import ValidationError
from operations_agent.catalog import CATALOG
from operations_agent.models import OrderItem, Order


def rejects(**data) -> bool:
    try:
        Order.model_validate(data)
    except ValidationError:
        return True
    return False


check("Catalog contains at least 3 products and one unavailable product", lambda: len(CATALOG) >= 3 and any(not product.available for product in CATALOG.values()))
available = next(product for product in CATALOG.values() if product.available)
unavailable = next((product for product in CATALOG.values() if not product.available), None)
valid_item = {"product_id": available.id, "quantity": 1}
check("Order accepts valid data", lambda: Order.model_validate({"customer": "Ana", "items": [valid_item]}).items[0].quantity == 1)
check("Order rejects zero quantity", lambda: rejects(customer="Ana", items=[{"product_id": available.id, "quantity": 0}]))
check("Order rejects negative quantity", lambda: rejects(customer="Ana", items=[{"product_id": available.id, "quantity": -3}]))
check("Order rejects an empty items list", lambda: rejects(customer="Ana", items=[]))
check("Order rejects an empty customer name", lambda: rejects(customer="", items=[valid_item]))
check("Order rejects customer names longer than 80 characters", lambda: rejects(customer="x" * 81, items=[valid_item]))
check("OrderItem has product_id and quantity", lambda: OrderItem(product_id="a", quantity=1).quantity == 1)

print("\n== Order registration tool ==")
from operations_agent import tools


def cfg(**extra) -> Settings:
    # Isolate the minimum-order rule unless a check explicitly sets it.
    # The course scenarios assume a minimum of zero for unrelated checks.
    extra.setdefault("minimum_order_amount", 0)
    return Settings(groq_api_key="test-only", _env_file=None, **extra)


def call(config, customer, items) -> dict:
    return json.loads(tools.register_order(config, customer, items))


tools.ORDERS.clear()
base = cfg(max_quantity_per_item=3, minimum_order_amount=0)
ok = call(base, "Ana", [valid_item])
check("Valid order registers and returns ok and total", lambda: ok.get("ok") is True and "total" in ok and len(tools.ORDERS) == 1)
before = len(tools.ORDERS)
check("Unknown product returns error and does not register", lambda: "error" in call(base, "Ana", [{"product_id": "no-existe", "quantity": 1}]) and len(tools.ORDERS) == before)
if unavailable:
    check("Unavailable product returns error and does not register", lambda: "error" in call(base, "Ana", [{"product_id": unavailable.id, "quantity": 1}]) and len(tools.ORDERS) == before)
check("Zero quantity returns error without registering or raising", lambda: "error" in call(base, "Ana", [{"product_id": available.id, "quantity": 0}]) and len(tools.ORDERS) == before)
check("Quantity above configured maximum returns error", lambda: "error" in call(base, "Ana", [{"product_id": available.id, "quantity": 4}]) and len(tools.ORDERS) == before)
check("Quantity maximum comes from configuration (4 passes with a limit of 5)", lambda: call(cfg(max_quantity_per_item=5), "Ana", [{"product_id": available.id, "quantity": 4}]).get("ok") is True)
minimum = cfg(minimum_order_amount=available.price + 1)
before = len(tools.ORDERS)
check("Order below configured minimum returns error and does not register", lambda: "error" in call(minimum, "Ana", [valid_item]) and len(tools.ORDERS) == before)
check("lookup_product returns price", lambda: "price" in json.loads(tools.lookup_product(available.name)))
check("lookup_product returns error for unknown product", lambda: "error" in json.loads(tools.lookup_product("zzzz-no-existe")))

print("\n== Suministros Norte business rules (Phase 11) ==")
available_products = [product for product in CATALOG.values() if product.available]
ids3 = [product.id for product in available_products[:3]]
most_expensive = max(available_products, key=lambda product: product.price)
limit = most_expensive.price * 2


def order_for(config, ids) -> dict:
    return call(config, "Ana", [{"product_id": product_id, "quantity": 1} for product_id in ids])


def example_variables() -> set[str]:
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    return {line.split("=")[0].strip() for line in lines if "=" in line and not line.strip().startswith("#")}


check("max_distinct_products exists and defaults to 3", lambda: cfg().max_distinct_products == 3)
before = len(tools.ORDERS)
check("Distinct products above limit return error without registering", lambda: "error" in order_for(cfg(max_distinct_products=2), ids3) and len(tools.ORDERS) == before)
check("Same order registers with max_distinct_products=3", lambda: order_for(cfg(max_distinct_products=3), ids3).get("ok") is True)
before = len(tools.ORDERS)
check("maximum_order_amount exists and defaults to 200", lambda: cfg().maximum_order_amount == 200)
check("Total above maximum returns error without registering", lambda: "error" in call(cfg(maximum_order_amount=limit), "Ana", [{"product_id": most_expensive.id, "quantity": 3}]) and len(tools.ORDERS) == before)
check("Total exactly at the configured maximum is accepted", lambda: call(cfg(maximum_order_amount=limit), "Ana", [{"product_id": most_expensive.id, "quantity": 2}]).get("ok") is True)
check(".env.example documents MAX_DISTINCT_PRODUCTS and MAXIMUM_ORDER_AMOUNT", lambda: {"MAX_DISTINCT_PRODUCTS", "MAXIMUM_ORDER_AMOUNT"} <= example_variables())
test_file = ROOT / "test_business_rules.py"
check("test_business_rules.py exists", test_file.exists)
def business_tests_pass() -> bool:
    result = subprocess.run([sys.executable, str(test_file)], capture_output=True, text=True, cwd=ROOT)
    return result.returncode == 0


check("test_business_rules.py finishes without errors", lambda: test_file.exists() and business_tests_pass())

passed = sum(1 for ok, _ in results if ok)
total = len(results)
print(f"\nResult: {passed} of {total} checks passed (adapted verifier)")
if passed != total:
    print("Review the lines marked with ✗. The test decides.")
sys.exit(0 if passed == total else 1)
