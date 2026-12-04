import pytest, httpx

from api_reliability import (
    is_retryable_status, 
    retry_operation,
    calculate_retry_delay,
    calculate_retry_delay_with_jitter,
    get_retry_after,
)

from types import SimpleNamespace
from unittest.mock import patch
from datetime import datetime, timezone
from email.utils import format_datetime


from openrouter.errors import (
    ServiceUnavailableResponseError,
    BadRequestResponseError,
    GatewayTimeoutResponseError,
    RequestTimeoutResponseError,
    EdgeNetworkTimeoutResponseError,
    TooManyRequestsResponseError,
)


@pytest.mark.parametrize(
    "status_code, expected",
    [
        (500, True),
        (502, True),
        (503, True),
        (504, True),
        (524, True),
        (529, True),
        (400, False),
        (401, False),
        (402, False),
        (429, False),
    ],
)

def test_is_retryable_status(status_code, expected):
    assert is_retryable_status(status_code) is expected


def test_retry_succeeds_on_third_attempt():
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise ConnectionError("Temporary connection failure")

        return "success"

    result = retry_operation(
        unreliable_operation,
        max_attempts=3,
        delay=0,
    )

    assert result == "success"
    assert attempts == 3


def test_retry_stops_after_max_attempts():
    attempts = 0

    def always_failing_operation():
        nonlocal attempts
        attempts += 1
        raise ConnectionError("Server unavailable")

    with pytest.raises(ConnectionError, match="Server unavailable"):
        retry_operation(
            always_failing_operation,
            max_attempts=3,
            delay=0,
        )

    assert attempts == 3


@pytest.mark.parametrize(
    "attempt, expected",
    [
        (0, 1.0),
        (1, 2.0),
        (2, 4.0),
        (3, 8.0),
    ],
)
def test_calculate_retry_delay(attempt, expected):
    result = calculate_retry_delay(attempt)

    assert result == expected



def test_retry_uses_exponential_backoff():
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise ConnectionError("Temporary failure")

        return "success"

    with patch(
        "api_reliability.calculate_retry_delay_with_jitter",
        side_effect=[0.5, 1.5],
    ) as mock_jitter:
        with patch("api_reliability.time.sleep") as mock_sleep:
            result = retry_operation(
                unreliable_operation,
                max_attempts=3,
                delay=1,
            )

    assert result == "success"
    assert attempts == 3
    assert mock_jitter.call_count == 2

    assert mock_sleep.call_args_list[0].args == (0.5,)
    assert mock_sleep.call_args_list[1].args == (1.5,)


@pytest.mark.parametrize(
    "attempt, max_delay",
    [
        (0, 1.0),
        (1, 2.0),
        (2, 4.0),
        (3, 8.0),
    ],
)
def test_retry_delay_with_jitter(attempt, max_delay):
    result = calculate_retry_delay_with_jitter(attempt)

    assert 0 <= result <= max_delay


def test_retry_respects_max_delay():
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise ConnectionError("Temporary failure")

        return "success"

    with patch(
        "api_reliability.calculate_retry_delay_with_jitter",
        return_value=15,
    ):
        with patch("api_reliability.time.sleep") as mock_sleep:
            result = retry_operation(
                unreliable_operation,
                max_attempts=2,
                delay=1,
                max_delay=10,
            )

    assert result == "success"
    assert attempts == 2
    mock_sleep.assert_called_once_with(10)


@pytest.mark.parametrize(
    "max_attempts, delay, max_delay",
    [
        (0, 1, 10),
        (-1, 1, 10),
        (3, -1, 10),
        (3, 1, -5),
    ],
)
def test_retry_rejects_invalid_parameters(
    max_attempts,
    delay,
    max_delay,
):
    with pytest.raises(ValueError):
        retry_operation(
            lambda: "success",
            max_attempts=max_attempts,
            delay=delay,
            max_delay=max_delay,
        )


def test_retry_recovers_from_openrouter_503():
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            error = ServiceUnavailableResponseError.__new__(
                ServiceUnavailableResponseError
            )
            raise error

        return "success"

    with patch("api_reliability.time.sleep") as mock_sleep:
        result = retry_operation(
            unreliable_operation,
            max_attempts=3,
            delay=0,
        )

    assert result == "success"
    assert attempts == 2
    mock_sleep.assert_called_once_with(0)


def test_retry_does_not_repeat_openrouter_400():
    attempts = 0

    def invalid_operation():
        nonlocal attempts
        attempts += 1

        error = BadRequestResponseError.__new__(
            BadRequestResponseError
        )
        raise error

    with patch("api_reliability.time.sleep") as mock_sleep:
        with pytest.raises(BadRequestResponseError):
            retry_operation(
                invalid_operation,
                max_attempts=3,
                delay=0,
            )

    assert attempts == 1
    mock_sleep.assert_not_called()


def test_retry_recovers_from_openrouter_504():
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            error = GatewayTimeoutResponseError.__new__(
                GatewayTimeoutResponseError
            )
            raise error

        return "success"

    with patch("api_reliability.time.sleep") as mock_sleep:
        result = retry_operation(
            unreliable_operation,
            max_attempts=3,
            delay=0,
        )

    assert result == "success"
    assert attempts == 2
    mock_sleep.assert_called_once_with(0)


@pytest.mark.parametrize(
    "error_class",
    [
        RequestTimeoutResponseError,
        EdgeNetworkTimeoutResponseError,
    ],
)
def test_retry_recovers_from_openrouter_timeouts(error_class):
    attempts = 0

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise error_class.__new__(error_class)

        return "success"

    with patch("api_reliability.time.sleep") as mock_sleep:
        result = retry_operation(
            unreliable_operation,
            max_attempts=3,
            delay=0,
        )

    assert result == "success"
    assert attempts == 2
    mock_sleep.assert_called_once_with(0)


@pytest.mark.parametrize(
    "header_value, expected",
    [
        ("5", 5.0),
        ("30", 30.0),
        ("0", 0.0),
        ("-2", None),
        ("invalid", None),
        (None, None),
    ],
)

def test_get_retry_after(header_value, expected):
    headers = {}

    if header_value is not None:
        headers["Retry-After"] = header_value

    response = httpx.Response(
        status_code=429,
        headers=headers,
    )

    error = SimpleNamespace(headers=response.headers)

    assert get_retry_after(error) == expected


def test_get_retry_after_http_date():
    current_time = datetime(
        2030, 10, 21, 7, 28, 0,
        tzinfo=timezone.utc,
    )

    retry_time = datetime(
        2030, 10, 21, 7, 28, 30,
        tzinfo=timezone.utc,
    )

    header_value = format_datetime(
        retry_time,
        usegmt=True,
    )

    response = httpx.Response(
        status_code=429,
        headers={"Retry-After": header_value},
    )

    error = SimpleNamespace(headers=response.headers)

    with patch("api_reliability.datetime") as mock_datetime:
        mock_datetime.now.return_value = current_time
        result = get_retry_after(error)

    assert result == 30.0


def test_get_retry_after_past_http_date():
    current_time = datetime(
        2030, 10, 21, 7, 28, 30,
        tzinfo=timezone.utc,
    )

    retry_time = datetime(
        2030, 10, 21, 7, 28, 0,
        tzinfo=timezone.utc,
    )

    header_value = format_datetime(
        retry_time,
        usegmt=True,
    )

    response = httpx.Response(
        status_code=429,
        headers={"Retry-After": header_value},
    )

    error = SimpleNamespace(headers=response.headers)

    with patch("api_reliability.datetime") as mock_datetime:
        mock_datetime.now.return_value = current_time
        result = get_retry_after(error)

    assert result is None


def test_retry_respects_retry_after_429():
    attempts = 0

    response = httpx.Response(
        status_code=429,
        headers={"Retry-After": "5"},
    )

    error = TooManyRequestsResponseError.__new__(
        TooManyRequestsResponseError
    )
    object.__setattr__(error, "headers", response.headers)

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise error

        return "success"

    with patch("api_reliability.time.sleep") as mock_sleep:
        result = retry_operation(
            unreliable_operation,
            max_attempts=3,
            delay=1,
            max_delay=10,
        )

    assert result == "success"
    assert attempts == 2
    mock_sleep.assert_called_once_with(5.0)


def test_retry_rejects_excessive_retry_after():
    attempts = 0

    response = httpx.Response(
        status_code=429,
        headers={"Retry-After": "60"},
    )

    error = TooManyRequestsResponseError.__new__(
        TooManyRequestsResponseError
    )
    object.__setattr__(error, "headers", response.headers)

    def unreliable_operation():
        nonlocal attempts
        attempts += 1
        raise error

    with patch("api_reliability.time.sleep") as mock_sleep:
        with pytest.raises(TooManyRequestsResponseError):
            retry_operation(
                unreliable_operation,
                max_attempts=3,
                delay=1,
                max_delay=10,
            )

    assert attempts == 1
    mock_sleep.assert_not_called()


def test_retry_429_without_retry_after_uses_jitter():
    attempts = 0

    response = httpx.Response(
        status_code=429,
    )

    error = TooManyRequestsResponseError.__new__(
        TooManyRequestsResponseError
    )
    object.__setattr__(error, "headers", response.headers)

    def unreliable_operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise error

        return "success"

    with patch(
        "api_reliability.calculate_retry_delay_with_jitter",
        return_value=0.75,
    ) as mock_jitter:
        with patch("api_reliability.time.sleep") as mock_sleep:
            result = retry_operation(
                unreliable_operation,
                max_attempts=3,
                delay=1,
                max_delay=10,
            )

    assert result == "success"
    assert attempts == 2

    mock_jitter.assert_called_once_with(0, 1)
    mock_sleep.assert_called_once_with(0.75)







