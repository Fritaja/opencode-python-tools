# OpenCode Python Tools

A collection of small Python utilities integrated with OpenCode through custom tools and the Model Context Protocol (MCP).

## Features

- Python CLI for classifying numbers as positive, negative, or zero.
- OpenCode custom tool implemented with a TypeScript wrapper.
- Local Python MCP server exposing the `classify` tool.
- Standalone MCP client for testing server communication.
- Automated tests using pytest.

## Requirements

- Python 3.11+
- OpenCode with support for custom tools and local MCP servers

## Installation

Clone the repository or open the project directory.

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Python CLI

Run the number validator:

```bash
python number_validator.py -8
```

Expected output:

```text
negative
```

## OpenCode Custom Tool

The custom tool is defined in:

`.opencode/tools/number-validator.ts`

Start OpenCode from the project directory and ask the agent to use the `number-validator` tool.

The TypeScript wrapper runs the Python script and returns its result.

## MCP Server

The MCP server is defined in:

`mcp_server.py`

It exposes the `classify` tool using the MCP Python SDK.

OpenCode MCP configuration is provided in `opencode.json`. The configuration uses relative paths and expects the virtual environment to be named `.venv`.

Check the connection:

```bash
opencode mcp list
```

**Current status:** The server connects successfully to OpenCode, but MCP tool availability inside the OpenCode agent has not yet been confirmed.

## MCP Client Test

Test the server directly:

```bash
python test_mcp_connection.py
```

Expected output:

```text
Available tools: ['classify']
Result: {'result': 'negative'}
```

## Automated Tests

Run:

```bash
python -m pytest -v
```

The project currently includes five test cases for number classification.

## Security

- Do not commit API keys, `.env` files, or virtual environments.
- Review AI-generated changes before accepting them.
- Keep OpenCode tool permissions approval-based.

## Project Status

The Python CLI, OpenCode custom tool, and standalone MCP client/server integration have been tested successfully.

OpenCode MCP tool exposure remains under investigation.