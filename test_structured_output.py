import pytest
from pydantic import ValidationError

from structured_output import NumberResult


def test_valid_classification():
    data = {
        "number": -8,
        "classification": "negative",
        "valid": True,
    }

    result = NumberResult.model_validate(data)

    assert result.number == -8.0
    assert result.classification == "negative"


def test_invalid_classification():
    data = {
        "number": -8,
        "classification": "unknown",
        "valid": True,
    }

    with pytest.raises(ValidationError):
        NumberResult.model_validate(data)


def test_logically_wrong_classification():
    data = {
        "number": -8,
        "classification": "positive",
        "valid": True,
    }

    with pytest.raises(ValidationError):
        NumberResult.model_validate(data)


def test_valid_json_response():
    json_response = """
    {
        "number": -8,
        "classification": "negative",
        "valid": true
    }
    """

    result = NumberResult.model_validate_json(json_response)

    assert result.number == -8.0
    assert result.classification == "negative"
    assert result.valid is True


def test_invalid_json_response():
    json_response = """
    {
        "number": -8,
        "classification": negative,
        "valid": true
    }
    """

    with pytest.raises(ValidationError):
        NumberResult.model_validate_json(json_response)


def test_missing_required_field():
    json_response = """
    {
        "number": -8,
        "classification": "negative"
    }
    """

    with pytest.raises(ValidationError):
        NumberResult.model_validate_json(json_response)



