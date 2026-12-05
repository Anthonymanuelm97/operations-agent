# ADR-001: Project Structure and Validation

## Context
The operations agent requires a maintainable, configurable, and reliable architecture.
## Decision
Separate configuration, data models, catalog, tools, system prompt, and agent orchestration into independent modules. Apply Pydantic and business rules as two validation layers.
## Alternatives Considered
A single-file implementation and hardcoded business rules were discarded because they reduce maintainability and testability.
## Consequences
The modular architecture improves separation of concerns, testing, and maintainability, at the cost of additional files and module dependencies.