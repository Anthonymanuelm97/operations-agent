## Project Context

- Project: operations-agent.
- Purpose: AI-powered operations agent for Suministros Norte.
- Language: Python.
- LLM provider: Groq.
- Data validation: Pydantic.
- Dependency and environment management: uv.
- Testing framework: pytest.
- Application package: operations_agent/.
- Automated tests: tests/.

# Copilot Instructions

- Write variables, functions, classes, filenames, comments, docstrings, and documentation in English. Provide concise explanations in Spanish.
- Use `uv run` to execute Python scripts and `uv add` to install dependencies.
- Keep application logic in `operations_agent/`; use `main.py` only as the application entry point. Centralize application settings in `operations_agent/config.py`.
- Never read, display, or modify `.env`. Never hardcode or expose API keys or credentials.
- Validate external input with the appropriate Pydantic models defined in `models.py`.
- Tool functions must return JSON strings and provide clear error messages for invalid input.
- Use descriptive names, type hints, and readable code.
- Explain proposed changes before editing. Preserve existing functionality and avoid unrelated file changes.
- Avoid unnecessary dependencies and architectural complexity.
- Do not claim an implementation is verified unless it has actually been tested.
- Never modify the instructor's `verificar_semana1.py` verification script.
- Ask for approval before making significant architectural changes or adding new dependencies.
- When proposing an implementation, briefly explain the reasoning, trade-offs, and how to validate it.

## Testing

- All automated tests must be located in the `tests/` directory.
- Never call the real Groq API during tests. Use the `FakeClient` provided in `tests/fakes.py`.