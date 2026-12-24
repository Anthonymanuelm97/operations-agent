import pytest
from types import SimpleNamespace

from operations_agent.errors import (
    InvalidResponse,
    ModelUnavailable,
    RequestRejected,
)
from operations_agent.model import call_model
from tests.fakes import (
    FakeClient,
    http_error,
    network_error,
    text,
    timeout_error,
)


def test_successful_first_attempt_calls_once_without_waiting(config):
    # Arrange
    response = text("Respuesta exitosa")
    client = FakeClient(response)
    delays = []

    # Act
    result = call_model(
        client,
        config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: 0,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 1
    assert delays == []


@pytest.mark.parametrize(
    "error_factory",
    [
        pytest.param(network_error, id="network_error"),
        pytest.param(timeout_error, id="timeout_error"),
        pytest.param(
            lambda: http_error(429),
            id="http_429",
        ),
        pytest.param(
            lambda: http_error(500),
            id="http_500",
        ),
        pytest.param(
            lambda: http_error(503),
            id="http_503",
        ),
    ],
)
def test_recoverable_error_retries_with_one_second_delay(
    config,
    error_factory,
):
    # Arrange
    response = text("Recuperado")
    client = FakeClient(error_factory(), response)
    delays = []

    # Act
    result = call_model(
        client,
        config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: 0,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 2
    assert delays == [1.0]


def test_three_failed_attempts_raise_model_unavailable(config):
    # Arrange
    client = FakeClient(
        network_error(),
        timeout_error(),
        http_error(503),
    )
    delays = []

    # Act / Assert
    with pytest.raises(ModelUnavailable):
        call_model(
            client,
            config,
            wait=delays.append,
            random_uniform=lambda minimum, maximum: 0,
            model="test-model",
        )

    assert client.calls == 3
    assert delays == [1.0, 2.0]


def test_four_attempts_use_exponential_delays(config):
    # Arrange
    test_config = config.model_copy(update={"max_attempts": 4})
    response = text("Recuperado")
    client = FakeClient(
        network_error(),
        timeout_error(),
        http_error(500),
        response,
    )
    delays = []

    # Act
    result = call_model(
        client,
        test_config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: 0,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 4
    assert delays == [1.0, 2.0, 4.0]


def test_delays_are_capped_by_max_delay(config):
    # Arrange
    test_config = config.model_copy(
        update={
            "max_attempts": 5,
            "base_delay": 10,
            "max_delay": 15,
        }
    )
    response = text("Recuperado")
    client = FakeClient(
        network_error(),
        timeout_error(),
        http_error(500),
        http_error(503),
        response,
    )
    delays = []

    # Act
    result = call_model(
        client,
        test_config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: 0,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 5
    assert delays == [10.0, 15.0, 15.0, 15.0]


def test_jitter_uses_maximum_to_increase_delay(config):
    # Arrange
    test_config = config.model_copy(update={"base_delay": 1.0})
    response = text("Recuperado")
    client = FakeClient(network_error(), response)
    delays = []

    # Act
    result = call_model(
        client,
        test_config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: maximum,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 2
    assert delays == [1.25]


def test_retry_after_overrides_calculated_delay(config):
    # Arrange
    response = text("Recuperado")
    client = FakeClient(http_error(429, retry_after=3), response)
    delays = []

    # Act
    result = call_model(
        client,
        config,
        wait=delays.append,
        random_uniform=lambda minimum, maximum: 0,
        model="test-model",
    )

    # Assert
    assert result is response
    assert client.calls == 2
    assert delays == [3.0]


def test_retry_after_above_max_delay_fails_without_retry(config):
    # Arrange
    test_config = config.model_copy(update={"max_delay": 30})
    client = FakeClient(http_error(429, retry_after=60))
    delays = []

    # Act / Assert
    with pytest.raises(ModelUnavailable):
        call_model(
            client,
            test_config,
            wait=delays.append,
            random_uniform=lambda minimum, maximum: 0,
            model="test-model",
        )

    assert client.calls == 1
    assert delays == []


@pytest.mark.parametrize(
    "status_code",
    [400, 401, 403],
)
def test_non_retryable_http_errors_raise_request_rejected(
    config,
    status_code,
):
    # Arrange
    client = FakeClient(http_error(status_code))
    delays = []

    # Act / Assert
    with pytest.raises(RequestRejected):
        call_model(
            client,
            config,
            wait=delays.append,
            random_uniform=lambda minimum, maximum: 0,
            model="test-model",
        )

    assert client.calls == 1
    assert delays == []


def test_empty_choices_raise_invalid_response(config):
    # Arrange
    client = FakeClient(SimpleNamespace(choices=[]))
    delays = []

    # Act / Assert
    with pytest.raises(InvalidResponse):
        call_model(
            client,
            config,
            wait=delays.append,
            random_uniform=lambda minimum, maximum: 0,
            model="test-model",
        )

    assert client.calls == 1
    assert delays == []
