# Role log - Nirmal Kumar (M4), Sprint 1, Platform and DevOps

> **Draft for Nirmal to edit.** This is individual evidence (brief §4), so the author must be able to explain every line.
> AI-assisted: drafted with Claude Code.

- **What I owned:**
  - The brief §3 Platform and DevOps deliverables:
    - Repo and CI skeleton: README with the team and roles, Makefile, CI workflow (ruff, pytest, eval gate, vitest, build).
    - Budgets and cost alarms: `infra/budgets/`, account and Bedrock budgets plus a cost-anomaly monitor.
  - On the team's behalf, I also ran and noted all seven discovery interviews (I-1 to I-7, `docs/01-discovery/README.md`).
  - I supplied the real AWS list prices to the cost model (`docs/02-value/token-cost-model.md`).
- **What I decided and why:**
  - **Mumbai (`ap-south-1`) as the pricing region.** Data must stay in the approved region (I-4, I-5) and the desk is in India. I excluded Nova 2.0 Lite because in Mumbai it is only offered cross-region.
  - **Price only in-region rows.** That covers Nova Lite and Claude Haiku 5.5 for B and Claude Sonnet 5.6 for C, with cache and reasoning tokens. A and B both come to ≈ $392/month and C to ≈ $1,795.
  - **Budget defaults of $500 (account) and $150 (Bedrock).** These are option B's run cost plus headroom for dev and eval runs, until the sponsor sets the pilot cap.
  - **Budgets as CloudFormation for now.** That way the alarm exists in Sprint 1 without pre-empting the CDK/Terraform decision in 4.6.
  - **Flagged that the vector store is over 90% of the A/B cost.** Retrieval-store choice (2.3) moves cost more than any prompt or model change does.
- **What I merged (PR links):** _sprint1/close-artefacts → main: add link_
- **What I would change:**
  - Deploy the budget stack on Day 3, not at sprint close.
  - Log real token counts from the first Converse call before estimating.
  - Share interview leading with the Client Lead, as the Day 2 deck intends.
