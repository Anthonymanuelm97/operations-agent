# Operations Agent — Suministros Norte

A Python-based conversational AI agent designed to assist customers with product inquiries and order registration for Suministros Norte.

The project integrates a Large Language Model (LLM) with Python tools, structured data validation, configurable business rules, and automated testing through a modular architecture.

## Features

- Conversational AI powered by Groq.
- Product catalog lookup and availability inquiries.
- LLM tool calling and tool execution.
- Order registration with customer confirmation instructions.
- In-memory conversation history and order storage.
- Pydantic structural data validation.
- Configurable business rules.
- Cumulative quantity validation for repeated products.
- Independent system prompt module.
- Automated verification and regression testing.
- Architecture documentation and Architecture Decision Records (ADR).

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core programming language |
| Groq API | LLM inference and tool calling |
| Pydantic | Structured data validation |
| Pydantic Settings | Environment-based configuration |
| uv | Dependency and environment management |
| Git | Version control |
| GitHub | Repository management and collaboration |
| Mermaid | Architecture visualization |
| GitHub Copilot | AI-assisted development |

## Project Structure

```text
operations-agent/
├── .github/
│   └── copilot-instructions.md
├── docs/
│   ├── decisions/
│   │   └── ADR-001*.md
│   └── arquitectura.md
├── operations_agent/
│   ├── __init__.py
│   ├── agent.py
│   ├── catalog.py
│   ├── config.py
│   ├── models.py
│   ├── system_prompt.py
│   └── tools.py
├── .env.example
├── .gitignore
├── main.py
├── pyproject.toml
├── README.md
├── test_business_rules.py
├── test_script.py
├── verify_week1.py
└── uv.lock
```

## Architecture

The application follows a modular architecture based on separation of concerns.

| Module | Responsibility |
|---|---|
| `main.py` | Console interface and application entry point |
| `agent.py` | LLM integration, conversation history, and tool orchestration |
| `system_prompt.py` | Agent behavior and instruction management |
| `config.py` | Centralized application configuration |
| `models.py` | Pydantic data models and structural validation |
| `catalog.py` | Product catalog and availability |
| `tools.py` | Tool execution, business validation, and order registration |

The agent uses the LLM to interpret customer requests and Python tools to retrieve authoritative product information and enforce business rules.

Additional architecture documentation:

- [Architecture Diagram](docs/arquitectura.md)
- [Architecture Decision Records](docs/decisions/)

## Business Rules

All orders pass through two validation layers:

### Structural Validation

Pydantic validates:

- Required customer information.
- Customer name length.
- Product identifiers.
- Positive item quantities.
- Non-empty order item lists.

### Business Validation

The application validates:

- Product existence.
- Product availability.
- Maximum cumulative quantity per product.
- Minimum order amount.
- Maximum order amount.
- Maximum number of distinct products per order.

Invalid orders return a structured error response and are not registered.

Business limits are configurable through environment variables without requiring changes to the application code.

## Installation

### Prerequisites

- Python 3.12 or later.
- uv.
- Git.
- A valid Groq API key.

### Clone the Repository

```bash
git clone https://github.com/Anthonymanuelm97/operations-agent.git
cd operations-agent
```

### Install Dependencies

```bash
uv sync
```

### Configure Environment Variables

Create a local `.env` file using `.env.example` as a template.

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Configure the following environment variables:

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API authentication key |
| `MODEL` | Groq language model identifier |
| `MAX_QUANTITY_PER_ITEM` | Maximum cumulative quantity per product |
| `MINIMUM_ORDER_AMOUNT` | Minimum allowed order amount |
| `MAX_DISTINCT_PRODUCTS` | Maximum distinct products per order |
| `MAXIMUM_ORDER_AMOUNT` | Maximum allowed order amount |

**Security:** Never commit your `.env` file, hardcode API keys, or expose credentials.

## Usage

Start the application:

```bash
uv run main.py
```

The agent accepts natural language requests through the console.

Example requests:

```text
¿Cuánto cuesta el cuaderno A4?

¿Está disponible el organizador de escritorio?

Quiero registrar un pedido de dos cuadernos A4 a nombre de Ana.
```

The agent is instructed to request explicit customer confirmation before registering an order.

Type `salir` or `exit` to terminate the application.

## Testing and Verification

### Business Rule and Regression Tests

Run the automated tests:

```bash
uv run test_business_rules.py
```

The test suite covers:

- Maximum distinct products per order.
- Maximum order amount.
- Boundary value validation.
- Cumulative quantities below the configured limit.
- Cumulative quantities exactly at the configured limit.
- Cumulative quantities above the configured limit.
- Application state preservation when orders are rejected.

### Adapted Course Verification

Run the verification script:

```bash
uv run verify_week1.py
```

This script is an adaptation of the original course verifier. It preserves the 36 assessment checks while adapting identifiers, file paths, and test configuration to the project's English naming conventions.

The original instructor verifier was not modified.

The branch-related verification is intended to be executed on the `f2/semana1` development branch before merging into `main`.

### Verification Results

| Verification Category | Result |
|---|---:|
| Git and secrets | 5/5 |
| Instructions and documentation | 3/3 |
| Configuration | 2/2 |
| Pydantic models | 8/8 |
| Order registration and tools | 9/9 |
| Business rules | 9/9 |
| **Total** | **36/36** |

Additional validation:

- Business rule and regression tests: **9/9 passed**.
- Live Groq API integration: **Verified**.
- Product lookup through tool calling: **Verified**.
- Independent system prompt integration: **Verified**.

```text
Result: 36 of 36 checks passed (adapted verifier)
```

## Security and Reliability

The project implements several security and reliability practices:

- API credentials managed through environment variables.
- Sensitive configuration excluded from version control.
- Structured validation of external input.
- Business rules enforced through Python rather than relying exclusively on the LLM.
- Structured JSON responses from tools.
- Regression testing for business rule changes.
- Separation of agent instructions from application logic.

## Current Limitations

- Conversation history and registered orders are stored in memory and are lost when the application closes.
- Customer confirmation relies on system prompt instruction following rather than deterministic application-level enforcement.
- LLM responses may occasionally contain unsupported assumptions.
- Advanced API error handling and retry mechanisms are not implemented.
- The application requires internet access and a valid Groq API key.
- The adapted verification script is not the unmodified instructor verification script.

## Future Improvements

- Persistent order storage.
- Deterministic customer confirmation workflows.
- API exception handling and retry mechanisms.
- Structured application logging.
- Expanded automated test coverage.
- Improved system prompt evaluation.
- Continuous Integration using GitHub Actions.

## Learning Objectives

This project demonstrates practical experience in:

- Python programming.
- AI agent development.
- Prompt engineering.
- LLM tool calling.
- Modular software architecture.
- Structured data validation.
- Configurable business logic.
- Automated and regression testing.
- AI-assisted development.
- Code auditing and refactoring.
- Technical documentation.
- Git and GitHub workflows.

## Development Approach

The project was developed through an incremental, AI-assisted engineering workflow combining prompt design, implementation, code review, independent validation, and iterative improvements.

GitHub Copilot was used as a coding assistant, while implementation decisions and verification results were reviewed throughout the development process.

## Project Status

**Week 1 implementation: Completed and verified using the adapted course verifier.**

The project serves as a foundational implementation for continued learning in AI Agent Development, Prompt Engineering, Python, and Software Engineering.