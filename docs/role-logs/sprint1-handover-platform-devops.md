# Handover note - Platform and DevOps, Sprint 1 -> Sprint 2

From: Nirmal Kumar (M4)  To: M5, Platform and DevOps in Sprint 2. Half a page.

- **Open issues:**
  - The budget stack is validated but **not deployed**. Run `make budgets-deploy EMAIL=<team email>`, confirm the SNS email, then run `make budgets-check` and record the result in `infra/budgets/README.md`.
  - Pricing Calculator estimates are saved and reconciled (`docs/03-options/README.md` §8: B $398.68, C $2,226.05). Two follow-ups remain: the estimates use cross-region inference routes, and the cache rate is 0%.
  - The pilot budget cap is waiting on the sponsor. Update `MonthlyLimitUsd` when it is set.
  - `gh` CLI and GitHub credentials are not set up in the Studio space, so PRs are opened from the browser.
- **Decisions made and why:**
  - Region `ap-south-1` (data residency).
  - In-region Nova Lite, Claude Haiku 5.5 and Claude Sonnet 5.6 as the price basis (`docs/03-options/cost_model.py`).
  - Budgets in CloudFormation until the 4.6 IaC choice.
  - CI already gates on the offline eval (`--min-accuracy 0.8`).
- **What to watch (Sprint 2: packaging and deploy scripts, knowledge base infra):**
  - The vector store is over 90% of the A/B run cost. Compare OpenSearch Serverless (2 OCU ≈ $361/month) with S3 Vectors before building the KB (2.3).
  - Regenerate data and tables with `make data` and `make value-model`. `test_synthetic_data.py` fails if `data/synthetic` is stale.
  - Keep SOP buckets and the KB in `ap-south-1` with KMS.
  - Log tokens per call from 2.1 onwards, so the cost model can move from assumed to measured.
  - One PR per increment (`sprint2/<id>-<slug>`), reviewed by a different role and merged before the next one starts. Sprint 1 went out as one large PR at sprint close.
