from mcp.server import MCPServer
from number_validator import classify_number
from openrouter_structured import classify_number_with_ai


mcp = MCPServer("number-validator-server")


@mcp.tool()
def classify(number: float) -> str:
    """Classify a number as positive, negative, or zero."""
    return classify_number(number)


@mcp.tool()
def classify_with_ai(number: float) -> dict:
    """Classify a number using OpenRouter AI and validate the result."""
    result = classify_number_with_ai(number)
    return result.model_dump()



if __name__ == "__main__":
    mcp.run(transport="stdio")
