import random
import time

from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    InternalServerError,
    RateLimitError,
)

from operations_agent.errors import (
    InvalidResponse,
    ModelUnavailable,
    RequestRejected,
)


RECOVERABLE_ERRORS = (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError,
)


def call_model(
    client,
    config,
    *,
    wait=time.sleep,
    random_uniform=random.uniform,
    **request,
):
    for attempt in range(1, config.max_attempts + 1):
        try:
            response = client.chat.completions.create(**request)
        except RECOVERABLE_ERRORS as error:
            if attempt >= config.max_attempts:
                raise ModelUnavailable(
                    "The model is unavailable after the maximum number of attempts."
                ) from error

            retry_after = None
            if isinstance(error, RateLimitError):
                headers = getattr(error.response, "headers", None)
                if headers is not None:
                    retry_after_header = headers.get("retry-after")
                    try:
                        retry_after = float(retry_after_header)
                    except (TypeError, ValueError):
                        retry_after = None

            if retry_after is not None:
                if retry_after < 0:
                    retry_after = None
                elif retry_after > config.max_delay:
                    raise ModelUnavailable(
                        "The retry-after delay exceeds the maximum allowed delay."
                    ) from error

            delay = min(
                config.base_delay * 2 ** (attempt - 1),
                config.max_delay,
            )
            if retry_after is not None:
                delay = max(delay, retry_after)

            delay += random_uniform(0, delay * 0.25)
            wait(delay)
            continue
        except APIStatusError as error:
            raise RequestRejected(
                "The model rejected the request."
            ) from error

        if not hasattr(response, "choices") or not response.choices:
            raise InvalidResponse(
                "The model response does not contain choices."
            )

        return response