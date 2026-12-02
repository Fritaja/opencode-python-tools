from typing import Literal
from typing import Self

from pydantic import (
    BaseModel,
    StrictBool,
    ValidationError,
    model_validator,
)

from number_validator import classify_number


class NumberResult(BaseModel):
    number: float
    classification: Literal["positive", "negative", "zero"]
    valid: StrictBool

    @model_validator(mode="after")
    def check_classification(self) -> Self:
        expected = classify_number(self.number)

        if self.classification != expected:
            raise ValueError(
                f"Expected '{expected}' for number {self.number}"
            )

        return self


def main():
    data = {
        "number": -8,
        "classification": "positive",
        "valid": True,
    }

    try:
        result = NumberResult.model_validate(data)
        print(result.model_dump())

    except ValidationError as error:
        print(error)


if __name__ == "__main__":
    main()
