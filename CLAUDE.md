# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

An **agentic inventory-replenishment POC** for an automotive-parts distributor. Six deterministic agents (Stock Monitor → Demand Forecast → Vendor Checker → Approval → PO Generator → Notification) detect stock breaches, size orders, route by autonomy tier, and notify the Demand Planner — with a human-in-the-loop gate on the draft path. The client's real stack (Palantir/Snowflake/AS400 + Blue Yonder/SCPO) is mocked by a single local SQLite database (`data/poc.db`) and a `write_po()` stub. The LLM is used **only** for two human-facing text edges (draft-PO justification narrative + notification body phrasing) and is never on the detection/forecasting/routing path.

## High-level architecture

- **`config.py`** — single source of truth for the random seed, the fixed reference date `2026-06-09`, sub-category list, all replenishment-policy knobs (`CRITICAL_LOW_RATIO`, `DEFAULT_LEAD_MULTIPLIER`, etc.), and the LLM provider chain. Tunable via env (`.env`).
- **`data/`** — SQLAlchemy 2.0 ORM. Eleven tables: source/analytics mocks (`inventory`, `sales_offtake`, `vendor_master`, `vendor_approval`, `promo_calendar`, `season_index`, `open_po`, `user_directory`), execution (`blue_yonder_po`), and cross-cutting (`notifications`, `audit_log`). The audit_log has SQLite triggers that **abort UPDATE/DELETE** — append-only at the DB level.
- **`agents/`** — six agents, one module each, plus shared `state.py` (`ReplenishmentState` carries `stock → forecast → vendor → decision → po → notification` slots), `enums.py` (`AutonomyTier` = AUTO_ISSUE / DRAFT_FOR_APPROVAL / SUPPRESS), `db.py` (single data-access layer, owns `append_audit()` and `next_po_number()`), and `mock_blue_yonder.py` (the dumb `write_po()` stub).
- **`orchestration/`** — LangGraph state graph (`graph.py`) with a three-way conditional fork after the Approval node. The draft path uses LangGraph's `interrupt` to pause the run, awaiting a `HumanDecision` via `Command(resume=...)`. The runner (`runner.py`) caches a single compiled graph with an in-memory `MemorySaver` checkpointer; `run_for_sku` / `run_batch` / `approve` / `reject` / `resume_run` are the public verbs. A run_id→thread_id registry (`_PAUSED_THREADS`) lets `approve()` / `reject()` take a `run_id` without the caller tracking the thread_id.
- **`llm/provider.py`** — the ONLY module that talks to an LLM. `generate_with_provider()` tries Gemini → Ollama → deterministic template and never raises; `config.USE_LLM=False` short-circuits straight to the template.
- **`ui/`** — Streamlit dashboard (`app.py`) over a thin `service.py` (runs/approves/rejects) and read-only `data_access.py` (selects). Server-side state in `st.session_state`. Presentation only.
- **`scripts/`** — `seed_data.py` (deterministic seed), `show_db.py` (eyeball the seed), `smoke_agents.py` (Phase-1 routing check), `validate_phase{1,2,3,4}.py` (acceptance gates), `export_csv.py`.
- **`tests/`** — pytest suites (run from `poc/`): `test_guardrails.py`, `test_hitl.py`, `test_audit.py`. Use the `no_llm` and `fresh_db` autouse fixtures from `conftest.py`.

The three autonomy tiers are the heart of the routing:
- **AUTO-ISSUE** — pre-approved vendor + SKU + MOQ cleared → PO written, status `ISSUED`.
- **DRAFT-FOR-APPROVAL** — vendor pending/suspended or no approved backup → draft, **pauses at `interrupt`**, then on human approval writes a PO with status `APPROVED` (attributed to the approver). On rejection, no PO; the `alternate_sourcing` flag is raised and a notice goes to the (mock) procurement desk.
- **SUPPRESS** — effective stock (on-hand + in-transit) already covers the threshold → no PO, audit row carries the exact effective-stock arithmetic.

## Common commands

Run all from the `poc/` directory with the venv activated.

```bash
# Setup (Python 3.11+)
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows
source .venv/bin/activate           # macOS/Linux
pip install -r requirements.txt
cp .env.example .env                # optional, only for LLM keys

# Build & inspect the database
python scripts/seed_data.py         # drops & recreates poc.db (deterministic)
python scripts/show_db.py           # row counts + scenario anchor rows

# Phase-by-phase acceptance gates
python scripts/smoke_agents.py      # S1/S2/S4 routing through agents 1-4
python scripts/validate_phase1.py   # Phase 1: agents + PO write guard
python scripts/validate_phase2.py   # Phase 2: graph + autonomy fork + HITL pause
python scripts/validate_phase3.py   # Phase 3: LLM edges
python scripts/validate_phase4.py   # Phase 4: guardrails + approve/reject + audit

# Run the pytest suites (guardrail / audit / HITL)
python -m pytest                    # all 18 tests under tests/
python -m pytest tests/test_hitl.py # one suite
python -m pytest -k approve         # filter by name

# Dashboard
streamlit run ui/app.py
```

Each `validate_phase*.py` exits non-zero on any regression — use them as pre-commit / pre-demo gates.

## Programmatic use

```python
from orchestration import runner

# Single-SKU: S1 auto-issue completes; S2 draft pauses; S4 suppress completes (no PO).
o = runner.run_for_sku("SKU-123")
paused = runner.run_for_sku("SKU-456", run_id="r1", thread_id="r1")

# Resume a paused draft by run_id (the dashboard key).
runner.approve("r1", decision="@planner", note="ok")  # writes 1 PO, status APPROVED
runner.reject("r2", reason="budget freeze")          # no PO, alternate-sourcing flagged

# Batch (S3): consolidates auto-issue SKUs by shared vendor; suspendeds fall out as drafts.
runner.run_batch([f"SKU-{n}" for n in range(701, 709)])
```

`runner.snapshot(thread_id)` reads the full checkpointed state for display. `runner.reset_graph()` drops the in-memory checkpointer and the paused-thread registry (used by the dashboard's "Run 6 AM scan" to start fresh after a re-seed).

## Determinism + LLM

Everything detection-side is reproducible from a fixed seed (`POC_RANDOM_SEED=42`), a fixed reference date (`POC_REFERENCE_DATE=2026-06-09`), and seeded `inventory.lead_multiplier` overrides for the S3 peak SKUs. All reads honour the reference date — no wall-clock. The LLM is gated by `USE_LLM` (default `true`); set `USE_LLM=false` for a fully offline, byte-stable demo. Test suites monkeypatch `config.USE_LLM = False` via the autouse `no_llm` fixture in `conftest.py`.

## Important conventions

- `agents/state.py` imports each agent's output model, so agent modules must reference `ReplenishmentState` only under `TYPE_CHECKING` to avoid an import cycle. Keep that pattern.
- The audit trail is the only evidence base — every agent appends to `audit_log` via `db.append_audit()` (single writer). Suppression audits carry the full effective-stock arithmetic under `details.effective_stock_calc` so "why no PO?" is defensible.
- The PO write guard lives in **one place**: `agents/po_generator._write_allowed()`. Don't add a second writer — `agents/mock_blue_yonder.write_po()` is intentionally dumb and refuses empty line lists.
- The draft path physically cannot reach `po_generator` without a human resume — the guardrail is enforced structurally by the graph's `interrupt`, not by convention. Any code that bypasses the graph (e.g. `runner.run_batch` calling `po_generator.generate_consolidated` directly) must do so only on `AutonomyTier.AUTO_ISSUE`.
- The deterministic template path is the demo's contract — when the LLM is unavailable, the same prose comes from `_fallback_narrative()` (draft justification) and `_template()` (notification). The system prompt forbids new facts, and the template body is the explicit fallback, so the notification can never gain an invented claim.
- All scripts that import from the project (`seed_data.py`, `smoke_agents.py`, `validate_phase*.py`, `ui/app.py`) prepend `_POC_ROOT` to `sys.path` because they're run as bare scripts. Mirror that pattern.

## Scenario anchors (what the seed must reproduce)

| # | SKU | Item | Stock | Expected route | Anchor |
|---|-----|------|-------|----------------|--------|
| S1 | SKU-123 | Detergent | 50/100 | AUTO-ISSUE | Vendor-ABC APPROVED, MOQ 500 cleared |
| S2 | SKU-456 | Shampoo | 30/150 | DRAFT | Vendor-XYZ PENDING; no approved backup |
| S3 | SKU-701..708 | Confectionery (Diwali) | all below | 7× AUTO-ISSUE + SKU-708 DRAFT (YZ1 SUSPENDED) | 3 consolidated POs by vendor; +50% season uplift |
| S4 | SKU-212 | Cooking Oil | 80/200 | SUPPRESS | open IN-TRANSIT PO-2025-00772 (1500u, ETA 2d) covers it |

## Where to look

- Architecture / state schema / HITL interrupt mechanics → `docs/orchestration.md`
- Every table and column → `docs/data_model.md`
- Per-agent input/output schemas and rules → `docs/agents.md`
- Autonomy-tier conditions table + the write guard → `docs/decision_logic.md` and `docs/guardrails.md`
- Audit event types and an example trail per scenario → `docs/audit.md`
- LLM prompts, fallback chain, provider switch → `docs/llm.md`
- Click-by-click dashboard walkthrough → `docs/demo_script.md`
