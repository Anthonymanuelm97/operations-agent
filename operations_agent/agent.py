import json
from typing import Any

from groq import Groq

from operations_agent.config import Settings
from operations_agent.system_prompt import SYSTEM_PROMPT
from operations_agent.tool_dispatcher import TOOLS, execute_tool


class Agent:
    def __init__(
        self,
        config: Settings,
        client: Groq | None = None,
    ) -> None:
        self.config = config
        self.client = (
            client
            if client is not None
            else Groq(api_key=config.groq_api_key.get_secret_value())
        )
        self.conversation_history: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def respond(self, message: str) -> str:
        self.conversation_history.append({"role": "user", "content": message})
        completion = self.client.chat.completions.create(
            model=self.config.model,
            messages=self.conversation_history,
            tools=TOOLS,
            tool_choice="auto",
        )
        assistant_message = completion.choices[0].message
        tool_calls = assistant_message.tool_calls

        if not tool_calls:
            response = assistant_message.content or ""
            self.conversation_history.append(
                {"role": "assistant", "content": response}
            )
            return response

        assistant_history_entry: dict[str, Any] = {
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in tool_calls
            ],
        }
        self.conversation_history.append(assistant_history_entry)

        for tool_call in tool_calls:
            name = tool_call.function.name
            try:
                arguments = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                result = json.dumps(
                    {"error": f"Invalid JSON arguments for tool '{name}'."}
                )
            else:
                result = execute_tool(self.config, name, arguments)

            self.conversation_history.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )
            print(f"[herramienta] {name} -> {result}")

        final_completion = self.client.chat.completions.create(
            model=self.config.model,
            messages=self.conversation_history,
        )
        final_message = final_completion.choices[0].message
        response = final_message.content or ""
        self.conversation_history.append(
            {"role": "assistant", "content": response}
        )
        return response
