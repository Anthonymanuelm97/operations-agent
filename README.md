# Operations Agent — Suministros Norte

A Python-based conversational AI agent designed to assist customers with product inquiries and order registration for Suministros Norte.

## Features

- Conversational AI powered by Groq.
- Product catalog lookup through LLM tool calling.
- In-memory conversation history and order storage.
- Customer confirmation before order registration through system prompt instructions.
- Pydantic structural validation.
- Configurable business rules.
- Cumulative quantity validation for repeated products.
- Independent and maintainable system prompt.
- Automated business rule and regression tests.

## Technology Stack

- Python
- Groq API
- Pydantic
- Pydantic Settings
- uv
- Git and GitHub
- Mermaid

## Installation

Install the project dependencies:

```bash
uv sync
```

Create a local `.env` file using `.env.example` as a template and provide your Groq API key.

Never commit your `.env` file or expose your credentials.

## Usage

```bash
uv run main.py
```

Enter a product inquiry or an order request in the console.

Type `salir` or `exit` to end the conversation.

## Testing

Run the automated business rule and regression tests:

```bash
uv run test_business_rules.py
```

The original course verification script, `verificar_semana1.py`, requires the academic naming conventions and must be executed against the compatible academic version.

## Architecture

- `config.py`: Centralized application settings.
- `models.py`: Pydantic data models.
- `catalog.py`: Product catalog.
- `tools.py`: Tool implementations and business rules.
- `agent.py`: LLM integration and tool orchestration.
- `system_prompt.py`: Agent behavior instructions.
- `main.py`: Console entry point.

Additional architecture documentation is available in [Architecture Diagram](docs/arquitectura.md) and [ADR-001](docs/decisiones/ADR-001-estructura.md).

## Current Limitations

- Orders and conversation history are stored in memory.
- Customer confirmation relies on LLM instruction following.
- LLM responses may occasionally contain unsupported assumptions.
- The application requires internet access and a valid Groq API key.

## Project Purpose

This project demonstrates practical skills in AI agent development, prompt engineering, Python programming, software architecture, input validation, automated testing, and version control.