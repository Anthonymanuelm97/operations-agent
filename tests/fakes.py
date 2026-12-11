"""Test doubles for testing the agent without calling Groq."""

import json
from types import SimpleNamespace


class FakeClient:
    """Simulate a Groq client with predefined responses."""

    def __init__(self, *responses):
        self._responses = list(responses)
        self.calls = 0
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(
                create=self._create
            )
        )

    def _create(self, **kwargs):
        self.calls += 1

        if not self._responses:
            raise AssertionError(
                "The agent requested more responses than expected."
            )

        return self._responses.pop(0)


def _response(message):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message)]
    )


def text(content):
    """Create a text response without tool calls."""
    return _response(
        SimpleNamespace(
            content=content,
            tool_calls=None,
        )
    )


def tool_call(name, arguments):
    """Create a response requesting a tool execution."""
    if not isinstance(arguments, str):
        arguments = json.dumps(arguments)

    call = SimpleNamespace(
        id="call-1",
        function=SimpleNamespace(
            name=name,
            arguments=arguments,
        ),
    )

    return _response(
        SimpleNamespace(
            content=None,
            tool_calls=[call],
        )
    )