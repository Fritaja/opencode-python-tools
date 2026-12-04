import pytest
import json
from pydantic import ValidationError
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from openrouter.errors import ServiceUnavailableResponseError, BadRequestResponseError

from openrouter_structured import (
    validate_ai_response,
    calculate_total_tokens,
    extract_usage,
    classify_number_with_ai,
    create_retry_config,
)


def test_valid_ai_response():
    response = """
    {
        "number": -8,
        "classification": "negative",
        "valid": true
    }
    """

    result = validate_ai_response(response)

    assert result.number == -8.0
    assert result.classification == "negative"
    assert result.valid is True


def test_invalid_ai_response():
    response = """
    {
        "number": -8,
        "classification": "positive",
        "valid": true
    }
    """

    with pytest.raises(ValidationError):
        validate_ai_response(response)


def test_calculate_total_tokens():
    result = calculate_total_tokens(102, 14)

    assert result == 116


def test_extract_usage():
    fake_usage = SimpleNamespace(
        prompt_tokens=102,
        completion_tokens=14,
        total_tokens=116,
        cost=0.000024,
    )

    result = extract_usage(fake_usage)

    assert result == {
        "prompt_tokens": 102,
        "completion_tokens": 14,
        "total_tokens": 116,
        "cost": 0.000024,
    }


def test_extract_usage_none():
    result = extract_usage(None)

    assert result is None


def test_classify_number_with_ai():
    fake_response = MagicMock()
    fake_response.choices[0].message.content = (
        '{"number": -8, "classification": "negative", "valid": true}'
    )

    with patch.dict(
        "os.environ",
        {"OPENROUTER_API_KEY": "test-key"},
    ):
        with patch("openrouter_structured.OpenRouter") as mock_client:
            mock_client.return_value.__enter__.return_value.chat.send.return_value = fake_response

            result = classify_number_with_ai(-8)

    assert result.number == -8
    assert result.classification == "negative"
    assert result.valid is True


def test_ai_returns_wrong_number():
    fake_response = MagicMock()
    fake_response.choices[0].message.content = (
        '{"number": 15, "classification": "positive", "valid": true}'
    )

    with patch.dict(
        "os.environ",
        {"OPENROUTER_API_KEY": "test-key"},
    ):
        with patch("openrouter_structured.OpenRouter") as mock_client:
            mock_client.return_value.__enter__.return_value.chat.send.return_value = fake_response

            with pytest.raises(ValueError, match="different number"):
                classify_number_with_ai(-8)


def test_create_retry_config():
    config = create_retry_config()

    assert config.strategy == "none"
    assert config.retry_connection_errors is False
    assert config.status_codes_override is None
    assert config.backoff.initial_interval == 1000
    assert config.backoff.max_interval == 10000
    assert config.backoff.exponent == 2.0
    assert config.backoff.max_elapsed_time == 30000


def test_openrouter_receives_retry_config(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-key")

    with patch("openrouter_structured.OpenRouter") as mock_openrouter:
        mock_openrouter.side_effect = RuntimeError("Stop after constructor")

        with pytest.raises(RuntimeError, match="Stop after constructor"):
            classify_number_with_ai(-8)

        mock_openrouter.assert_called_once()

        kwargs = mock_openrouter.call_args.kwargs

        assert kwargs["api_key"] == "fake-test-key"
        assert kwargs["timeout_ms"] == 30000
        assert kwargs["retry_config"].strategy == "none"
        assert kwargs["retry_config"].retry_connection_errors is False


def test_classify_number_retries_after_503(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-key")

    error = ServiceUnavailableResponseError.__new__(
        ServiceUnavailableResponseError
    )

    successful_response = MagicMock()
    successful_response.choices[0].message.content = json.dumps(
        {
            "number": -8,
            "classification": "negative",
            "valid": True,
        }
    )

    with patch("openrouter_structured.OpenRouter") as mock_openrouter:
        mock_client = mock_openrouter.return_value.__enter__.return_value

        mock_client.chat.send.side_effect = [
            error,
            successful_response,
        ]

        with patch("api_reliability.time.sleep") as mock_sleep:
            result = classify_number_with_ai(-8)

    assert result.number == -8
    assert result.classification == "negative"
    assert result.valid is True

    assert mock_client.chat.send.call_count == 2
    mock_sleep.assert_called_once()


def test_classify_number_does_not_retry_400(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-key")

    error = BadRequestResponseError.__new__(
        BadRequestResponseError
    )

    with patch("openrouter_structured.OpenRouter") as mock_openrouter:
        mock_client = mock_openrouter.return_value.__enter__.return_value
        mock_client.chat.send.side_effect = error

        with patch("api_reliability.time.sleep") as mock_sleep:
            with pytest.raises(BadRequestResponseError):
                classify_number_with_ai(-8)

    assert mock_client.chat.send.call_count == 1
    mock_sleep.assert_not_called()


def test_classify_number_stops_after_three_503_errors(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-key")

    error = ServiceUnavailableResponseError.__new__(
        ServiceUnavailableResponseError
    )

    with patch("openrouter_structured.OpenRouter") as mock_openrouter:
        mock_client = mock_openrouter.return_value.__enter__.return_value
        mock_client.chat.send.side_effect = error

        with patch("api_reliability.time.sleep") as mock_sleep:
            with pytest.raises(ServiceUnavailableResponseError):
                classify_number_with_ai(-8)

    assert mock_client.chat.send.call_count == 3
    assert mock_sleep.call_count == 2


def test_invalid_ai_response_does_not_trigger_retry(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-test-key")

    invalid_response = MagicMock()
    invalid_response.choices[0].message.content = json.dumps(
        {
            "number": -8,
            "classification": "positive",
            "valid": True,
        }
    )

    with patch("openrouter_structured.OpenRouter") as mock_openrouter:
        mock_client = mock_openrouter.return_value.__enter__.return_value
        mock_client.chat.send.return_value = invalid_response

        with patch("api_reliability.time.sleep") as mock_sleep:
            with pytest.raises(ValueError):
                classify_number_with_ai(-8)

    assert mock_client.chat.send.call_count == 1
    mock_sleep.assert_not_called()