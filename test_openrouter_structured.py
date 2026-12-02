import pytest
from pydantic import ValidationError
from types import SimpleNamespace

from openrouter_structured import (
    validate_ai_response,
    calculate_total_tokens,
    extract_usage,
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


