"""Adapted Practice 2A verifier. Run from the repository root:

    uv run python verify_week2.py

Based on the instructor's verificar_semana2a.py. Keeps the 18 checks,
13 mutation cases and 26-test / 11-mutation thresholds. The reference
implementation is translated to the project's English API, with its
existing cumulative quantity rule and RegisteredOrder storage contract.
Only temporary copies are executed; no .env or virtualenv is copied.
Do not inspect the hidden mutation definitions during the challenge.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
MIN_TESTS = 26
MIN_BUGS = 11

REFERENCE = '''import json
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
    return _error(f"Product not found: {name.strip()}. Please search for another product.")


def register_order(config: Settings, customer: str, items: list[dict]) -> str:
    try:
        order = Order.model_validate({"customer": customer, "items": items})
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error['loc']) or 'order'}: {error['msg']}"
            for error in exc.errors()
        )
        return _error(f"Invalid order: {details}")
    if len({item.product_id for item in order.items}) > config.max_distinct_products:
        return _error(f"Order exceeds the maximum of {config.max_distinct_products} distinct products.")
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
            return _error(f"Quantity for {item.product_id} exceeds the per-item limit of {config.max_quantity_per_item}.")
        total += product.price * item.quantity
    if total < config.minimum_order_amount:
        return _error(f"Order total {total} is below the minimum of {config.minimum_order_amount}.")
    if total > config.maximum_order_amount:
        return _error(f"Order total {total} exceeds the maximum of {config.maximum_order_amount}.")
    registered_order = RegisteredOrder(
        customer=order.customer,
        items=order.items,
        total=total,
    )
    ORDERS.append(registered_order)
    return _result({"ok": True, "order": len(ORDERS), "total": total})
'''

# Hidden mutations: one independent replacement per case. The storage
# corruption case bypasses validation to simulate corruption after validation.
MUTATIONS = [
    ("b01", "The quantity limit rejects the exact maximum.",
     "accumulated_quantities[item.product_id] > config.max_quantity_per_item",
     "accumulated_quantities[item.product_id] >= config.max_quantity_per_item"),
    ("b02", "The minimum order rejects the exact minimum.",
     "total < config.minimum_order_amount", "total <= config.minimum_order_amount"),
    ("b03", "The total ignores quantity.", "product.price * item.quantity", "product.price"),
    ("b04", "Unavailable products are accepted.", "if not product.available:", "if False:"),
    ("b05", "Product lookup becomes case-sensitive.",
     "normalized_name = name.strip().lower()", "normalized_name = name.strip()"),
    ("b06", "Order numbering starts at zero.", '"order": len(ORDERS)', '"order": len(ORDERS) - 1'),
    ("b07", "The total loses its decimal part.",
     '"total": total})', '"total": int(total)})'),
    ("b08", "The distinct-product limit rejects the exact maximum.",
     "> config.max_distinct_products", ">= config.max_distinct_products"),
    ("b09", "The maximum order amount rejects the exact maximum.",
     "total > config.maximum_order_amount", "total >= config.maximum_order_amount"),
    ("b10", "An unknown product is silently ignored.",
     'return _error(f"Unknown product: {item.product_id}.")', "continue"),
    ("b11", "Repeated lines of the same product count as distinct products.",
     "len({item.product_id for item in order.items})", "len(order.items)"),
    ("b12", "The stored order loses its products.",
     "ORDERS.append(registered_order)",
     'ORDERS.append(registered_order.model_copy(update={"items": []}))'),
    ("b13", "The stored order has a zero total.", "total=total,", "total=0,"),
]

# Block ordinary Python network connections during tests. This is a guard
# against accidental API calls, not an OS-level network sandbox.
NETWORK_GUARD = '''import socket

_original_connect = socket.socket.connect
_original_connect_ex = socket.socket.connect_ex


def _guarded_connect(self, address):
    if self.family in (socket.AF_INET, socket.AF_INET6):
        raise AssertionError("Network access is forbidden during verification.")
    return _original_connect(self, address)


def _guarded_connect_ex(self, address):
    if self.family in (socket.AF_INET, socket.AF_INET6):
        raise AssertionError("Network access is forbidden during verification.")
    return _original_connect_ex(self, address)


def _blocked(*args, **kwargs):
    raise AssertionError("Network access is forbidden during verification.")

socket.socket.connect = _guarded_connect
socket.socket.connect_ex = _guarded_connect_ex
socket.create_connection = _blocked
socket.getaddrinfo = _blocked
'''


def run(command, cwd=ROOT, timeout=90):
    excluded = {
        "GROQ_API_KEY", "MODEL", "MAX_QUANTITY_PER_ITEM", "MINIMUM_ORDER_AMOUNT",
        "MAX_DISTINCT_PRODUCTS", "MAXIMUM_ORDER_AMOUNT", "PYTHONPATH",
        "PYTEST_ADDOPTS", "PYTEST_PLUGINS",
    }
    env = {key: value for key, value in os.environ.items() if key.upper() not in excluded}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    try:
        return subprocess.run(command, cwd=cwd, env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return subprocess.CompletedProcess(command, 99, "", type(exc).__name__)


def read_file(relative_path):
    path = ROOT / relative_path
    return path.read_text(encoding="utf-8-sig") if path.is_file() else ""


def copy_project(destination):
    """Copy only code/tests/config needed to execute pytest, never secrets."""
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".env*", ".git", ".venv", ".pytest_cache")
    for name in ("operations_agent", "tests"):
        shutil.copytree(ROOT / name, destination / name, ignore=ignore)
    shutil.copy2(ROOT / "pyproject.toml", destination / "pyproject.toml")
    (destination / "_verify_network_guard.py").write_text(NETWORK_GUARD, encoding="utf-8")


def run_pytest(source=None, stop_early=False):
    # Reuse the interpreter already selected by uv; no symlinks or uv sync.
    with tempfile.TemporaryDirectory(prefix="week2_verifier_") as temp:
        destination = Path(temp)
        copy_project(destination)
        if source is not None:
            (destination / "operations_agent" / "tools.py").write_text(source, encoding="utf-8")
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                   "-p", "_verify_network_guard"]
        if stop_early:
            command.append("-x")
        return run(command, cwd=destination)


def build_mutations():
    compile(REFERENCE, "reference", "exec")
    result = []
    for key, hint, old, new in MUTATIONS:
        if REFERENCE.count(old) != 1 or old == new:
            raise ValueError(f"Invalid mutation definition: {key}")
        source = REFERENCE.replace(old, new, 1)
        compile(source, key, "exec")
        result.append((key, hint, source))
    if len(result) != 13 or len({source for _, _, source in result}) != 13:
        raise ValueError("Expected 13 distinct mutation definitions.")
    return result


def passed_count(result):
    match = re.search(r"\b(\d+) passed\b", result.stdout)
    return int(match.group(1)) if match else 0


def main():
    if not all((ROOT / path).exists() for path in ("operations_agent", "tests", "pyproject.toml")):
        print("Run this verifier from the operations-agent repository root.")
        return 1
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    results = []

    def check(label, condition, help_text=""):
        results.append((label, bool(condition), help_text))

    # 1. Structure, testing techniques and skill (9 checks).
    skill_path = ".github/skills/write-tests/SKILL.md"
    for path in ("tests/conftest.py", "tests/fakes.py", ".github/copilot-instructions.md", skill_path):
        check(f"Exists: {path}", (ROOT / path).is_file())
    test_files = sorted((ROOT / "tests").glob("test_*.py"))
    check("At least 3 test_*.py files", len(test_files) >= 3)
    test_code = "\n".join(path.read_text(encoding="utf-8-sig") for path in test_files)
    check("Uses @pytest.mark.parametrize", "parametrize" in test_code)
    fixtures = read_file("tests/conftest.py")
    check("Uses an autouse fixture with yield", bool(re.search(r"autouse\s*=\s*True", fixtures)) and "yield" in fixtures)
    check("Agent tested with FakeClient", "FakeClient" in read_file("tests/test_agent.py"))
    front = read_file(skill_path).splitlines()
    end = next((i for i, line in enumerate(front[1:], 1) if line.strip() == "---"), 0)
    metadata = "\n".join(front[1:end]) if front and front[0].strip() == "---" and end else ""
    check("Skill has name and description", bool(re.search(r"^name:\s*write-tests\s*$", metadata, re.M))
          and bool(re.search(r"^description:\s*\S", metadata, re.M)))

    # 2. Dependency injection (1 check), in a secret-free copy.
    with tempfile.TemporaryDirectory(prefix="week2_signature_") as temp:
        destination = Path(temp)
        copy_project(destination)
        signature = run([sys.executable, "-c", "import inspect; from operations_agent.agent import Agent; print('client' in inspect.signature(Agent.__init__).parameters)"], cwd=destination)
    check("Agent(config, client=...) accepts an injected client", signature.returncode == 0 and signature.stdout.strip().endswith("True"))

    # 3. Original suite (2 checks).
    suite = run_pytest()
    count = passed_count(suite)
    check("Project suite passes without .env or real Groq key", suite.returncode == 0,
          (suite.stdout + suite.stderr)[-500:])
    check(f"At least {MIN_TESTS} passing tests (found {count})", count >= MIN_TESTS)

    # 4. Correct reference and mutation challenge (2 checks).
    mutants = build_mutations()
    baseline = run_pytest(REFERENCE)
    base_ok = baseline.returncode == 0 and passed_count(baseline) == count and count > 0
    check("Tests pass against the correct adapted reference", base_ok,
          (baseline.stdout + baseline.stderr)[-500:])
    killed, survivors, inconclusive = [], [], []
    if base_ok and suite.returncode == 0:
        for key, hint, source in mutants:
            result = run_pytest(source, stop_early=True)
            # Exit 1 with a reported failed test is evidence of a detected
            # defect. Collection failures, timeouts, etc. are not credited.
            if result.returncode == 1 and re.search(r"\b[1-9]\d* failed\b", result.stdout):
                killed.append(key)
            elif result.returncode == 0 and passed_count(result) == count:
                survivors.append(hint)
            else:
                inconclusive.append(key)
        print("\nBug hunter: hints for surviving mutations")
        for hint in survivors:
            print(f"  Escaped: {hint}")
        if not survivors and not inconclusive:
            print("  None. All mutations detected.")
        if inconclusive:
            print("  Inconclusive runs (not credited): " + ", ".join(inconclusive))
    else:
        print("\nBug hunter skipped: fix the baseline suite first.")
    check(f"Bug hunter: {len(killed)}/{len(mutants)} detected (minimum {MIN_BUGS})",
          len(killed) >= MIN_BUGS and not inconclusive,
          "Write a test for one surviving hint, then rerun the verifier.")

    # 5. Git (4 checks). The key scan matches the original HEAD-only scope.
    branch = run(["git", "branch", "--show-current"])
    check("On branch semana2-pruebas", branch.returncode == 0 and branch.stdout.strip() == "semana2-pruebas")
    commits = run(["git", "rev-list", "--count", "HEAD"])
    n = commits.stdout.strip()
    check("At least 6 commits in history", commits.returncode == 0 and n.isdigit() and int(n) >= 6)
    status = run(["git", "status", "--porcelain"])
    check("No uncommitted changes", status.returncode == 0 and not status.stdout.strip(), "Commit pending work in the final phase.")
    keys = run(["git", "grep", "-lE", "gsk_[A-Za-z0-9]{20,}", "HEAD"])
    check("No matching Groq key in tracked HEAD files", keys.returncode == 1 and not keys.stdout.strip(), "A match or Git error requires review; never print secrets.")

    print()
    for label, ok, help_text in results:
        print(("[PASS] " if ok else "[FAIL] ") + label)
        if not ok and help_text:
            print("       -> " + help_text.strip().replace("\n", " ")[:500])
    passed = sum(ok for _, ok, _ in results)
    print(f"\n{passed}/{len(results)} checks passed.")
    return 0 if passed == len(results) == 18 else 1


if __name__ == "__main__":
    sys.exit(main())
