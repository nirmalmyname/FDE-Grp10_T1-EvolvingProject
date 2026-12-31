# Role log - Nirmal Kumar (M4), Sprint 1, Platform and DevOps

AI-assisted: written with Claude Code (brief §4 disclosure). I can explain every line; see the [cover-work Q&A](sprint1-nirmal-kumar-cover-qa.md).

**What I owned**
- **My role (brief §3):**
  - *Repo and CI skeleton:* README, Makefile, CI (ruff, pytest, eval gate, vitest, build).
  - *Budgets and cost alarms:* `infra/budgets/` (account and Bedrock budgets, anomaly monitor).
  - *Sandbox ready (1.0):* first Converse call recorded in spike S-1.
- **Cover for the Architect (M2):** cost model (`cost_model.py`, in-region prices), the two Pricing Calculator estimates (B $398.68, C $2,226.05), the options matrix and ADR-001.
- **Cover (co-ownership split):** drafted the Client Lead items. These are the 7 synthetic interviews, the stakeholder map, the pain-point screen, the problem statement, the value case and ROI, and the readout. Rahul Joshi (fictional team member) is the Client Lead reviewer. I also built the AI Builder's synthetic data pack, and, for Trust and Eval (M5), drafted the success criteria and baseline, the risk register and the data-sensitivity inventory. The criteria and option weights come from the sponsor interview (I-1).

**What I decided and why**
- **Mumbai region, in-region prices only:** data must stay in the approved region.
- **First Converse call:** used `in.anthropic.claude-haiku-5-5` (1.4 s, 46 in / ~86 out tokens).
  - It exposed a bug: Haiku 5.5 rejects `temperature`. I fixed it in `BedrockConverseClient` and added a test.
  - That profile also routes to Hyderabad. I logged under R-07 that I used it before EA and InfoSec approval.
- **Did not deploy the budget stack:** the sandbox is a shared lab account already at $1,506 against a $25 budget. An account-wide budget would alert on the cohort's spend, not ours. I recorded the check and three options in `infra/budgets/README.md`.
- **Fixed review findings in the open:**
  - B1, pilot coverage: one figure throughout.
  - B2, SSI + allocation share: 48% measured vs 55% stated.
  - The readout states the eval gap (SOP citation 4/5).
- **Budgets as CloudFormation for now:** moved to CDK/Terraform in 4.6.

**What I merged**
- Branch `sprint1/close-artefacts` (from `9558acd`) is pushed. The PR to `main` is **not opened yet**, so nothing is merged and there is no cross-role review. Add the PR URL here once it is open.

**What I would change**
- Open one PR per increment from Day 2, and commit across the days, not all at sprint close.
- Run `make smoke` and check the account's budget setup on Day 3, before estimating anything.
- Push earlier for real owners of Client Lead and AI Builder, instead of covering them myself.
