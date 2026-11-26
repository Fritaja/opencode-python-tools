# AGENTS.md

## Project

- OpenCode Python Tools: small Python utilities callable by OpenCode as custom tools; later may expose selected functions through a local MCP server.
- Python 3 is the primary language; Python 3.14.2 is available locally. Use TypeScript/JavaScript only for OpenCode custom tool wrappers when needed.
- Repository is currently empty: no source, dependencies, virtualenv, tests, build config, package boundaries, or entrypoints. Do not assume tooling is installed.

## Setup and commands

- Planned local environment: `python3 -m venv .venv`.
- Install pytest only when testing is introduced and after explicitly verifying what is already available.
- Run tests with `python -m pytest -v` once pytest tests exist.
- No build, lint, typecheck, or codegen commands are configured. Do not invent commands or claim a tool exists without checking.

## Structure

- Python utilities will initially be standalone scripts.
- OpenCode custom wrappers may later live in `.opencode/tools/`.
- A local MCP server is a later phase, not current architecture.

## Conventions

- Favor simple, readable Python: clear function names, small functions, explicit input validation and error handling.
- Add pytest tests for new functionality.
- Avoid unnecessary dependencies and abstractions.
- Keep `.venv`, `.env`, caches, and secrets out of Git. Use environment variables for credentials.
- Add or update a README explaining installation and usage when those exist.

## Agent workflow and safety

- Explain proposed changes before implementing them.
- Wait for explicit approval before editing files, running commands, or installing dependencies.
- Do not create Git commits or push without permission.
- Do not access the network without permission.
- Never read, print, log, or commit API keys or other secrets.
- Keep shell and editing permissions approval-based.
