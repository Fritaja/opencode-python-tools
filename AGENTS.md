# AGENTS.md

## Project

OpenCode Python Tools is a Python learning project demonstrating CLI utilities, OpenCode custom tools, MCP integration, and AI-powered classification using OpenRouter.

## Tech Stack

- Python 3.11+
- MCP Python SDK
- OpenRouter Python SDK
- Pydantic
- pytest
- OpenCode
- TypeScript for custom tool wrappers

## Project Structure

- `number_validator.py` — deterministic number classification.
- `openrouter_structured.py` — OpenRouter API integration, structured outputs, and usage tracking.
- `structured_output.py` — Pydantic response model and validation.
- `mcp_server.py` — MCP server exposing `classify` and `classify_with_ai`.
- `test_mcp_connection.py` — standalone MCP client.
- `test_*.py` — automated pytest tests.
- `.opencode/tools/` — OpenCode custom tools.
- `opencode.json` — OpenCode MCP configuration.
- `requirements.txt` — Python dependencies.

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Testing

Run automated tests:

```bash
python -m pytest -q
```

Latest verified result: 18 tests passed.

## Development Guidelines

- Write simple, readable, maintainable Python.
- Prefer small, reusable functions.
- Use type hints and explicit error handling.
- Validate external AI responses with Pydantic.
- Add automated tests for new functionality.
- Mock external API calls in unit tests.
- Avoid unnecessary dependencies.

## Security

- Never read, print, log, or commit API keys.
- Use environment variables for credentials.
- Keep `.venv`, `.env`, caches, and secrets out of Git.
- Review AI-generated code before accepting changes.
- Require explicit approval for network access, package installation, file modifications, Git commits, and pushes.
- Keep OpenCode permissions approval-based.

## Agent Workflow

- Explain proposed changes before implementing them.
- Wait for approval before modifying files or executing commands.
- Do not make Git commits or push changes without permission.
- Run relevant tests after changes.
- Update documentation when functionality changes.
```

### Korak 2 — Spremi promjenu

Nakon `Cmd + S` pokreni:

```bash
git add AGENTS.md
git commit -m "Update agent instructions for current project architecture"
```

Zatim:

```bash
git status --short
```

Ako posljednja naredba ne ispiše ništa, sve promjene su spremljene.

---

## Nakon toga objavljujemo projekt

Već smo potvrdili da GitHub CLI radi i da si prijavljen kao `Fritaja`.

Sljedeća naredba bit će:

```bash
gh repo create opencode-python-tools --public --source=. --remote=origin --push
```

Ona će stvoriti **javni repozitorij** i poslati našu Git povijest na GitHub. Dosadašnje provjere nisu pronašle ništa sumnjivo, iako nijedna automatizirana provjera ne može jamčiti otkrivanje svih mogućih tajni.

**Pošalji mi rezultat commita i `git status --short`.** Ako je sve čisto, prelazimo na objavu.
