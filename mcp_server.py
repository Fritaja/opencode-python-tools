from mcp.server import MCPServer
from number_validator import classify_number


mcp = MCPServer("number-validator-server")


@mcp.tool()
def classify(number: float) -> str:
    """Classify a number as positive, negative, or zero."""
    return classify_number(number)


if __name__ == "__main__":
    mcp.run(transport="stdio")
