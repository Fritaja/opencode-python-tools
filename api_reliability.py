import time
import random

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from openrouter.errors import (
    ServiceUnavailableResponseError,
    GatewayTimeoutResponseError,
    RequestTimeoutResponseError,
    EdgeNetworkTimeoutResponseError,
    TooManyRequestsResponseError,
)


RETRYABLE_STATUS_CODES = {500, 502, 503, 504, 524, 529}


def is_retryable_status(status_code: int) -> bool:
    return status_code in RETRYABLE_STATUS_CODES


def calculate_retry_delay(attempt: int, base_delay: float = 1.0) -> float:
    return base_delay * (2 ** attempt)


def calculate_retry_delay_with_jitter(
    attempt: int,
    base_delay: float = 1.0,
) -> float:
    max_delay = calculate_retry_delay(attempt, base_delay)
    return random.uniform(0, max_delay)



def get_retry_after(error: TooManyRequestsResponseError) -> float | None:
    value = error.headers.get("Retry-After")

    if value is None:
        return None

    try:
        seconds = float(value)
    except ValueError:
        try:
            retry_date = parsedate_to_datetime(value)
        except (TypeError, ValueError, IndexError, OverflowError):
            return None

        if retry_date.tzinfo is None:
            retry_date = retry_date.replace(tzinfo=timezone.utc)

        seconds = (
            retry_date - datetime.now(timezone.utc)
        ).total_seconds()

    if not 0 <= seconds < float("inf"):
        return None

    return seconds





def retry_operation(
    operation,
    max_attempts=3,
    delay=1,
    max_delay=10,
):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    if delay < 0 or max_delay < 0:
        raise ValueError("Delays cannot be negative")

    for attempt in range(max_attempts):
        try:
            return operation()

        except (
            ConnectionError,
            TimeoutError,
            ServiceUnavailableResponseError,
            GatewayTimeoutResponseError,
            RequestTimeoutResponseError,
            EdgeNetworkTimeoutResponseError,
            TooManyRequestsResponseError,
        ) as error:
            if attempt == max_attempts - 1:
                raise

            if isinstance(error, TooManyRequestsResponseError):
                retry_after = get_retry_after(error)

                if retry_after is not None:
                    if retry_after > max_delay:
                        raise

                    time.sleep(retry_after)
                    continue

            wait_time = calculate_retry_delay_with_jitter(
                attempt,
                delay,
            )

            time.sleep(min(wait_time, max_delay))

