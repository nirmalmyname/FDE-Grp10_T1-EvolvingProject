# Role log - Nirmal Kumar (M4), Sprint 1, Platform and DevOps

AI-assisted: written with Claude Code (brief §4 disclosure). I can explain every line.

- **What I owned:**
  - **My role (brief §3, Platform and DevOps):**
    - Repo and CI skeleton: README with the team and deliverable owners, Makefile targets, CI (ruff, pytest, offline eval gate, vitest, build).
    - Budgets and cost alarms: `infra/budgets/` (account $500 and Bedrock $150 budgets, cost-anomaly monitor, `make budgets-check`).
  - **Supporting the Solution Architect (Rahul Bhosale):** in-region AWS list prices for the cost model (`docs/03-options/cost_model.py`), and the two AWS Pricing Calculator estimates (B $398.68, C $2,226.05), reconciled in `docs/03-options/README.md` §8.
  - **Co-ownership split: cover for the unfilled seats.** No available member holds Client Lead or AI Builder in Sprint 1 (README team table), so I covered these:

    | Deliverable | Seat covered | Where |
    |-------------|--------------|-------|
    | Seven discovery interviews (I-1 to I-7) and synthesis | Client Lead | `docs/01-discovery/README.md` |
    | Stakeholder map, pain-point screen, problem statement | Client Lead | `docs/01-discovery/` |
    | Value case: process maps, value narrative, ROI model v1 | Client Lead | `docs/02-value/README.md`, `roi_model.py` |
    | 10-minute readout deck (1.9) | Client Lead | `docs/03-options/readout/` |
    | Synthetic data pack (300 breaks, 5,000 trades, 150 counterparties) and data profile | AI Builder | `data/synthetic/`, `backend/scripts/generate_synthetic_data.py` |

  - **Left to their owners:**
    - Rahul Bhosale (Solution Architect): options matrix, ADR-001 and the cost-model decisions.
    - Vivek Joshi (Trust and Eval): success criteria SC-1 to SC-10 and risk register R-01 to R-12.
- **What I decided and why:**
  - **Mumbai (`ap-south-1`), in-region price rows only.** Data must stay in the approved region (I-4, I-5). I excluded Nova 2.0 Lite because in Mumbai it is only offered cross-region. I flagged that the calculator offered only Geo/Global routes, and raised R-07 to medium likelihood.
  - **Calculator entry assumptions recorded, not hidden:**
    - whole-number requests per minute;
    - Claude Sonnet 5.5 in place of 5.6;
    - Lambda with the request count only (free tier, $0);
    - cache rate 0%, because caching is not yet defined.

    These explain the gap to the model.
  - **Synthetic data calibrated to the client's own numbers** (22.0 min, 35% escalated, 6.3% open after T+2), so the baselines, ROI and cost model all come from one reproducible source.
  - **Budgets as CloudFormation for now.** The alarm exists in Sprint 1 without pre-empting the CDK/Terraform decision in 4.6.
  - **Reported honest gaps:** the vector store is over 90% of the A/B cost, and the to-be time of 14.1 min just misses SC-2 (≤ 14 min).
- **What I merged (PR links):**
  - Pull request `sprint1/close-artefacts` → `main` (7 commits, `9558acd` … `49e682d`), review requested from Rahul Bhosale (Architect) and Vivek Joshi (Trust and Eval): <https://github.com/nirmalmyname/FDE-Grp10_T1-EvolvingProject/compare/main...sprint1/close-artefacts>. Replace this with the PR URL once it is open.
- **What I would change:**
  - Raise PRs per increment with cross-role review from Day 2, instead of one large PR at sprint close.
  - Deploy the budget stack on Day 3, and log real token counts from the first Converse call before estimating.
  - Push earlier for named owners of Client Lead and AI Builder, rather than covering two extra seats myself.
