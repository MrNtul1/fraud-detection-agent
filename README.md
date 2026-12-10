# Fraud Detection Agent

AI-assisted fraud detection demo with MCP tools, declared specialist agents, an
agent runner, shared deterministic scoring, optional LLM review, and a FastAPI
dashboard backend.

## Architecture

- `fraud_detection_agent/` contains the shared scoring and transaction-context
  logic used by every surface.
- `tools/tools_server.py` exposes the shared scoring functions as MCP tools.
- `agents/` declares the amount, country, anomaly, and orchestrator agents.
- `agents/runner.py` wires those declarations into an executable runner.
- `llm/` contains provider wrappers and the shared tool-calling loop.
- `apps/fraud_dashboard/backend/` uses the same scoring core and can request an
  LLM review for an existing transaction.

## Running

```bash
python main.py
python -m agents.runner --limit 20
python run_fraud_detection.py
python llm_orchestrator.py
```

By default the deterministic runners process the full input file. Use `--limit`
when you want a smaller sample.

## Dashboard LLM Secrets

Production-style configuration is environment-first:

```bash
FRAUD_DASHBOARD_LLM_PROVIDER=openai
FRAUD_DASHBOARD_LLM_API_KEY=...
```

Provider-specific environment variables such as `OPENAI_API_KEY`,
`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`, and
`OPENROUTER_API_KEY` are also supported. Local database key storage is disabled
unless `FRAUD_DASHBOARD_ALLOW_INSECURE_LOCAL_SECRETS=true` is set explicitly.

## Checks

```bash
python -m pip install -e ".[dev]"
python scripts/run_checks.py
```

CI runs ruff, black, pytest, and mypy through the same script.
