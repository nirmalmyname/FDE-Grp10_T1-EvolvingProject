# sdc backend

Python 3.12+, managed with [uv](https://docs.astral.sh/uv/). Lint/format with ruff, tests with pytest.
Project overview and agent graph: [../README.md](../README.md).

```bash
uv sync                                  # create .venv from uv.lock
uv add <pkg>                             # runtime dependency (updates pyproject + uv.lock)
uv add --dev <pkg>                       # dev-only dependency
uv run sdc-api                           # FastAPI on :8000 (docs at /docs)
uv run pytest                            # unit tests (offline, FakeLLM)
uv run pytest -m aws                     # tests that need real AWS credentials
uv run ruff check . && uv run ruff format --check .
uv run python evals/run_evals.py         # offline eval over the golden set
uv run python scripts/converse_smoke.py --model-id <id>   # increment 1.0: first real Converse call
```

| Package | What lives there | Next increment |
|---------|------------------|----------------|
| `sdc.api` | FastAPI routes for the ops console | - |
| `sdc.agent` | LangGraph graph, typed state, nodes, prompts, tool client | 2.2, 2.6, 2.7 |
| `sdc.llm` | Bedrock Converse client, FakeLLM, structured output + retry | 2.1 |
| `sdc.rag` | SOP ingest + cited retrieval (local / Bedrock KB) | 2.3, 2.5 |
| `sdc.mcp_servers` | Read-only trade and SSI MCP servers | 2.7 |
| `sdc.integrations` | Settlement Core batch-file bridge | 3.4 |
| `sdc.guardrails` | Account-number redaction | 3.7 |
| `sdc.observability` | Redacting logs, Langfuse hook | 4.3 |
| `sdc.domain` | Pydantic models, read-only data access | - |

Open work is marked in code as `TODO(sprint-X.Y)` - `grep -rn "TODO(sprint" src` lists it by increment.
Config is `SDC_*` env vars or `backend/.env` (copy `.env.example`); never commit secrets.
