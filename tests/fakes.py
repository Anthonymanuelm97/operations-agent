
import json
from types import SimpleNamespace

import httpx
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    RateLimitError,
)


class FakeClient:
    """Simulate model responses and exceptions without calling Groq."""

    def __init__(self, *responses):
        self._responses = list(responses)
        self.calls = 0
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self._create)
        )

    def _create(self, **kwargs):
        self.calls += 1

        if not self._responses:
            raise AssertionError(
                "The agent requested more responses than expected."
            )

        response = self._responses.pop(0)

        if isinstance(response, Exception):
            raise response

        return response


def _response(message):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message)]
    )


def text(content):
    """Create a model response containing text."""
    return _response(
        SimpleNamespace(content=content, tool_calls=None)
    )


def with_usage(response, input_tokens, output_tokens):
    """Add simulated token usage to a model response."""
    response.usage = SimpleNamespace(
        prompt_tokens=input_tokens,
        completion_tokens=output_tokens,
    )
    return response


def tool_call(name, arguments):
    """Create a model response requesting a tool execution."""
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
        SimpleNamespace(content=None, tool_calls=[call])
    )


_REQUEST = httpx.Request(
    "POST",
    "https://api.groq.com/openai/v1/chat/completions",
)


def http_error(status_code, retry_after=None):
    """Create a simulated HTTP error from the Groq SDK."""
    headers = (
        {"retry-after": str(retry_after)}
        if retry_after is not None
        else {}
    )

    response = httpx.Response(
        status_code,
        headers=headers,
        request=_REQUEST,
    )

    error_class = {
        400: BadRequestError,
        401: AuthenticationError,
        429: RateLimitError,
    }.get(
        status_code,
        InternalServerError if status_code >= 500 else APIStatusError,
    )

    return error_class(
        "Simulated error",
        response=response,
        body=None,
    )


def network_error():
    """Create a simulated connection failure."""
    return APIConnectionError(request=_REQUEST)


def timeout_error():
    """Create a simulated timeout failure."""
    return APITimeoutError(request=_REQUEST)
