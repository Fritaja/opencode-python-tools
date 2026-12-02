import os

from openrouter import OpenRouter
from pydantic import ValidationError

from structured_output import NumberResult


def validate_ai_response(content: str) -> NumberResult:
    return NumberResult.model_validate_json(content)



def main():
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        print("OpenRouter API key is missing.")
        return

    with OpenRouter(api_key=api_key) as client:
        response = client.chat.send(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Classify the number -8. "
                        "Return only JSON with these fields: "
                        "number, classification, valid. "
                        "Set valid to true."
                    ),
                }
            ],
            
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "number_result",
                    "strict": True,
                    "schema": {
                        **NumberResult.model_json_schema(),
                        "additionalProperties": False,
                    },
                },
            },

            max_completion_tokens=120,
            stream=False,
        )

    content = response.choices[0].message.content

    if not isinstance(content, str) or not content:
        print("AI returned no text response.")
        return

    try:
        result = validate_ai_response(content)
        print("Validated result:", result.model_dump())
    except ValidationError as error:
        print("Validation failed:", error)


if __name__ == "__main__":
    main()
