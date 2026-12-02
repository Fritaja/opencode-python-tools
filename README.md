# OpenCode Python Tools

Python utilities and AI-powered tools integrated with OpenCode through the Model Context Protocol (MCP).

This project demonstrates how to build Python tools, expose them through an MCP server, connect them to AI agents, and integrate LLM APIs with structured output validation.

## Features

- Python CLI for classifying numbers as positive, negative, or zero.
- OpenCode custom tool implemented with a TypeScript wrapper.
- Local Python MCP server with two tools:
  - `classify` — deterministic Python classification.
  - `classify_with_ai` — AI-powered classification using OpenRouter.
- OpenRouter API integration using the official Python SDK.
- Structured JSON responses with JSON Schema.
- Pydantic validation of AI-generated responses.
- API response time, token usage, and cost tracking.
- Automated tests using pytest.
- Mocked API tests that run without making paid requests.

## Tech Stack

- Python
- OpenCode
- Model Context Protocol (MCP)
- OpenRouter API
- Pydantic
- JSON Schema
- pytest
- Git

## Requirements

- Python 3.11+
- OpenCode for agent integration
- An OpenRouter API key for AI-powered classification

## Installation

Clone the repository:

```bash
git clone https://github.com/Fritaja/opencode-python-tools.git
cd opencode-python-tools
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Python CLI

Classify a number directly:

```bash
python number_validator.py -8
```

Output:

```text
negative
```

This operation uses regular Python logic without an AI model.

## OpenRouter Configuration

The AI-powered functionality requires an OpenRouter API key.

Set the environment variable:

```bash
export OPENROUTER_API_KEY="your-api-key"
```

Never commit API keys to Git.

The environment variable must be available to the process running the MCP server.

## Structured AI Classification

Run:

```bash
python openrouter_structured.py
```

The example sends a classification request to OpenRouter using `openai/gpt-4o-mini`.

The response is validated using a Pydantic model and JSON Schema.

Example output from a successful API call:

```text
API response time: 1.40 seconds
Prompt tokens: 102
Completion tokens: 14
Total tokens: 116
API cost: $0.000024
Validated result: {'number': -8.0, 'classification': 'negative', 'valid': True}
```

API usage, costs, and response times vary between requests.

## MCP Server

The MCP server is implemented in:

`mcp_server.py`

It exposes two tools.

### classify

Uses Python logic to classify a number.

Example input:

```json
{
  "number": -8
}
```

Result:

```text
negative
```

### classify_with_ai

Sends the number to OpenRouter, validates the structured AI response using Pydantic, and returns a Python dictionary.

Example result:

```json
{
  "number": -8.0,
  "classification": "negative",
  "valid": true
}
```

The implementation also verifies that the AI returned the number originally requested.

## OpenCode Integration

The project includes an MCP configuration in `opencode.json`.

The configuration uses the Python interpreter inside `.venv`.

Check the MCP connection:

```bash
opencode mcp list
```

Start OpenCode:

```bash
opencode
```

Open a new session in Build mode.

Example prompt:

```text
Use the MCP tool number-validator-mcp_classify_with_ai
to classify the number -8.

Do not modify any files.
Show the exact result returned by the tool.
```

Both MCP tools have been successfully tested with OpenCode.

The AI-powered MCP tool requires an OpenRouter API key and makes a paid API request.

## OpenCode Custom Tool

The project also includes a TypeScript custom tool:

`.opencode/tools/number-validator.ts`

This tool executes the Python number validator and returns its output to OpenCode.

It provides an alternative to the MCP integration.

## MCP Client Test

Test the MCP server directly:

```bash
python test_mcp_connection.py
```

Example output:

```text
Available tools: ['classify', 'classify_with_ai']
Result: {'result': 'negative'}
```

This test calls only the regular Python classification tool.

## Automated Tests

Run all tests:

```bash
python -m pytest -q
```

Latest verified result:

```text
18 passed
```

The test suite covers:

- Positive, negative, and zero classification.
- Valid and invalid JSON responses.
- Pydantic validation and logical consistency.
- Missing required fields.
- Token calculations and usage extraction.
- AI classification with mocked API responses.
- Detection of AI responses containing an incorrect number.

Mocked tests do not require a live OpenRouter API connection.

## Security

- Keep API keys in environment variables.
- Never commit secrets or `.env` files.
- Keep the virtual environment outside version control.
- Review AI-generated code before accepting changes.
- Use approval-based permissions in OpenCode.
- Monitor API usage and costs.

## Project Status

The Python CLI, OpenCode custom tool, MCP server, OpenRouter integration, structured output validation, and automated tests have been successfully tested.

This is a hands-on learning project focused on Python development, LLM integrations, tool calling, testing, and AI agent workflows.

## Author

Goran Paracki

GitHub: https://github.com/Fritaja
