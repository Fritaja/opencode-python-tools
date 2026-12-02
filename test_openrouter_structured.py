import pytest
from pydantic import ValidationError

from openrouter_structured import validate_ai_response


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
