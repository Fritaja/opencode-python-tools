import os
import time
from openrouter import OpenRouter
from pydantic import ValidationError
from structured_output import NumberResult
from openrouter.utils.retries import RetryConfig, BackoffStrategy
from api_reliability import retry_operation



def validate_ai_response(content: str) -> NumberResult:
    return NumberResult.model_validate_json(content)


def calculate_total_tokens(prompt_tokens: int, completion_tokens: int) -> int:
    return prompt_tokens + completion_tokens


def extract_usage(usage):
    if usage is None:
        return None

    return {
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens,
        "cost": getattr(usage, "cost", None),
    }


def create_retry_config() -> RetryConfig:
    return RetryConfig(
        strategy="none",
        backoff=BackoffStrategy(
            initial_interval=1000,
            max_interval=10000,
            exponent=2.0,
            max_elapsed_time=30000,
        ),
        retry_connection_errors=False,
    )


def classify_number_with_ai(number: float) -> NumberResult:
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise RuntimeError("OpenRouter API key is missing.")

    with OpenRouter(
        api_key=api_key,
        retry_config=create_retry_config(),
        timeout_ms=30000,
    ) as client:

        def send_request():
            return client.chat.send(
                model="openai/gpt-4o-mini",
                messages=[
                {
                    "role": "user",
                    "content": (
                        f"Classify the number {number}. "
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


        response = retry_operation(
            send_request,
            max_attempts=3,
            delay=1,
            max_delay=10,
        )


    content = response.choices[0].message.content

    if not isinstance(content, str) or not content:
        raise ValueError("AI returned no text response.")

    result = validate_ai_response(content)

    if result.number != number:
        raise ValueError("AI returned a different number.")

    return result



def main():
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        print("OpenRouter API key is missing.")
        return

    with OpenRouter(api_key=api_key) as client:
        start_time = time.perf_counter()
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

        elapsed_time = time.perf_counter() - start_time

        print(f"API response time: {elapsed_time:.2f} seconds")

    
    
    usage_data = extract_usage(response.usage)

    if usage_data is not None:
        print("Prompt tokens:", usage_data["prompt_tokens"])
        print("Completion tokens:", usage_data["completion_tokens"])
        print("Total tokens:", usage_data["total_tokens"])

        cost = usage_data["cost"]

        if cost is not None:
            print(f"API cost: ${cost:.6f}")
        else:
            print("API cost: not available in SDK response")
    else:
        print("Token usage not available.")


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
