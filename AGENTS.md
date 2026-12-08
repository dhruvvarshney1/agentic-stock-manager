# Repository Guidelines

## Project Structure & Module Organization

This Python 3.11+ proof of concept implements an inventory-replenishment workflow. Core agent modules live in `agents/`; keep one agent per module and shared contracts in `agents/state.py` and `agents/enums.py`. LangGraph orchestration belongs in `orchestration/`, SQLAlchemy models and database setup in `data/`, LLM integration in `llm/`, and the Streamlit presentation layer in `ui/`. Place executable maintenance and acceptance utilities in `scripts/`, tests in `tests/`, and design notes in `docs/`. `config.py` is the central location for policy and environment-driven settings. The generated SQLite database is `data/poc.db` and should not be treated as source.

## Build, Test, and Development Commands

Run commands from the repository root with an activated virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/seed_data.py
python -m pytest
python scripts/validate_phase4.py
streamlit run ui/app.py
```

`seed_data.py` recreates deterministic demo data. Pytest runs the guardrail, audit, and human-in-the-loop suites. The `validate_phase*.py` scripts are phase-specific acceptance gates and exit nonzero on regressions. The final command starts the dashboard locally.

## Coding Style & Naming Conventions

Use four-space indentation, type hints, concise docstrings, and `from __future__ import annotations`. Follow standard Python naming: `snake_case` for modules, functions, and variables; `PascalCase` for Pydantic/ORM classes; and `UPPER_SNAKE_CASE` for constants. Keep deterministic business rules outside the LLM layer. To avoid import cycles, agent modules should import `ReplenishmentState` only under `TYPE_CHECKING`. No formatter or linter is configured, so match nearby code and keep imports organized.

## Testing Guidelines

Use pytest and name files `test_<area>.py` and functions `test_<behavior>`. Reuse the autouse `fresh_db` and `no_llm` fixtures in `conftest.py`; tests must remain offline and reproducible. Run a focused suite with `python -m pytest tests/test_hitl.py` or filter with `python -m pytest -k approve`. Add regression tests for changes to routing, PO-write guards, audit records, or approval flows.

## Commit & Pull Request Guidelines

This repository has no commit history yet. Use short, imperative commit subjects, optionally scoped, such as `agents: enforce MOQ guard`. Keep commits focused. Pull requests should describe the behavior change, list validation commands run, link relevant issues, and include screenshots for Streamlit UI changes. Call out schema, configuration, guardrail, or deterministic-seed changes explicitly; never commit secrets or a populated `.env`.
