import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    async with Client(server) as client:
        tools = await client.list_tools()
        print("Available tools:", [tool.name for tool in tools.tools])

        result = await client.call_tool(
            "classify",
            {"number": -8},
        )
        print("Result:", result.structured_content)


if __name__ == "__main__":
    asyncio.run(main())
