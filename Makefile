.PHONY: install dev-api dev-web dev-web-studio smoke data cost-model value-model budgets-deploy budgets-check test lint format eval check

install:          ## install backend + frontend dependencies
	cd backend && uv sync
	cd frontend && npm ci

dev-api:          ## FastAPI on http://127.0.0.1:8000 (docs at /docs)
	cd backend && uv run sdc-api

dev-web:          ## React dev server on http://127.0.0.1:5173
	cd frontend && npm run dev

dev-web-studio:   ## React dev server behind the SageMaker Studio Jupyter proxy
	cd frontend && VITE_BASE=/jupyterlab/default/proxy/absolute/5173/ npm run dev

smoke:            ## increment 1.0: one real Bedrock Converse call (needs SDC_BEDROCK_MODEL_ID)
	cd backend && uv run python scripts/converse_smoke.py

data:             ## regenerate the synthetic data pack (data/synthetic + success-criteria baseline)
	cd backend && uv run python scripts/generate_synthetic_data.py

cost-model:       ## regenerate the A/B/C cost model tables in docs/03-options/README.md
	python3 docs/03-options/cost_model.py

value-model: cost-model   ## regenerate success-criteria baseline + ROI tables in docs/02-value/README.md
	python3 docs/02-value/roi_model.py > /dev/null

budgets-deploy:   ## Sprint 1 budgets + cost alarms (EMAIL=you@example.com [LIMIT=500] [BEDROCK_LIMIT=150])
	infra/budgets/budgets.sh deploy $(EMAIL) $(or $(LIMIT),500) $(or $(BEDROCK_LIMIT),150)

budgets-check:    ## "budget alarm checked": spend vs limit and alert state
	infra/budgets/budgets.sh check

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run typecheck

format:
	cd backend && uv run ruff format . && uv run ruff check --fix .

test:
	cd backend && uv run pytest
	cd frontend && npm test

eval:             ## offline eval over the golden set
	cd backend && uv run python evals/run_evals.py

check: lint test eval   ## everything CI runs
