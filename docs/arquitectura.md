# Suministros Norte Agent Architecture

## Runtime architecture and tool calling flow

```mermaid
flowchart LR
    Customer["Customer"]
    Main["Console interface<br/>main.py"]
    Settings["Centralized configuration<br/>Settings"]
    Agent["Agent class"]
    History["Conversation history"]
    SystemPrompt["System prompt module<br/>system_prompt.py"]
    Groq["LLM client<br/>Groq by default; injectable"]
    ToolDefinitions["Tool definitions<br/>tool_dispatcher.py: TOOLS"]
    Dispatcher["Tool dispatcher<br/>tool_dispatcher.py: execute_tool()"]
    BusinessOperations["Business operations<br/>tools.py"]
    Lookup["Product lookup<br/>lookup_product()"]
    Register["Order registration<br/>register_order()"]
    Catalog["Product catalog<br/>CATALOG"]
    Pydantic["Pydantic structural validation"]
    PydanticError["Invalid order JSON error"]
    Rules["Business rule validation"]
    Accumulated["Accumulated quantity validation"]
    Orders["In-memory order storage<br/>ORDERS"]
    Success["Successful JSON response"]

    Customer -->|"Console message"| Main
    Main -->|"Loads configuration"| Settings
    Settings -->|"Configures and is passed to"| Agent
    Main -->|"Creates Agent"| Agent
    SystemPrompt -->|"Provides SYSTEM_PROMPT"| Agent

    Agent -->|"Appends system, user, assistant, and tool messages"| History
    History -->|"Provides messages"| Groq
    ToolDefinitions -->|"Describes available tools"| Groq
    Groq -->|"Tool call or text response"| Agent

    Agent -->|"Tool call and arguments"| Dispatcher
    Dispatcher -->|"Delegates business operations"| BusinessOperations
    BusinessOperations -->|"lookup_product"| Lookup
    BusinessOperations -->|"register_order and Settings"| Register
    Lookup -->|"Reads product data"| Catalog
    Register -->|"Validates with Pydantic models"| Pydantic
    Pydantic -->|"Validation failure"| PydanticError
    Pydantic -->|"Validated order"| Rules
    PydanticError -->|"JSON error result"| Dispatcher
    Rules -->|"Accumulates quantities by product ID"| Accumulated
    Accumulated -->|"Checks configured quantity limit"| Settings
    Rules -->|"Checks availability, distinct products, and totals"| Catalog
    Rules -->|"Reads Settings-driven business rules"| Settings

    Lookup -->|"JSON lookup result"| Dispatcher
    Rules -->|"Rejected order JSON result"| Dispatcher
    Rules -->|"Accepted order data"| Register
    Register -->|"Appends accepted order"| Orders
    Register -->|"Generates successful JSON response"| Success
    Success -->|"JSON success result"| Dispatcher

    Dispatcher -->|"Tool result"| Agent
    Agent -->|"Appends tool result to conversation history"| History
    History -->|"Sends tool result back to model"| Groq
    Groq -->|"Final response"| Agent
    Agent -->|"Response"| Main
    Main -->|"Console output"| Customer
```

## Execution summary

The customer enters a message through the console interface in `main.py`. The interface loads `Settings` and creates an `Agent`. The `Agent` stores the system prompt and the conversation in `conversation_history`, then sends the history and `TOOLS` from `tool_dispatcher.py` to the language model. The `Agent` creates a real Groq client by default, or accepts a supplied compatible client through its optional `client` parameter. A fake client can be supplied for testing; no fake-client infrastructure is included in the application.

If the language model decides to call a tool, the `Agent` dispatches the call through `execute_tool()` in `tool_dispatcher.py`. The dispatcher validates tool-call arguments and delegates to business operations in `tools.py`. Product lookup uses `lookup_product()` and reads `CATALOG`. Order registration uses `register_order()`, validates the request with Pydantic models, checks the configured business rules, and appends accepted orders to `ORDERS`.

The tool result is appended to the conversation history and returned to Groq. Groq produces the final customer-facing response, which the `Agent` returns to `main.py` and the console.

If Groq responds without a tool call, the `Agent` stores the assistant response and returns it directly to the console.
