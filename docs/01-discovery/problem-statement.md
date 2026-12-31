# Problem statement (increment 1.5)

One page. Must be confirmed by the client role-player.

**Status:** v1 final for Sprint 1, pending client sign-off · Owner: Client Lead (Rahul Joshi (fictional team member); drafted by Nirmal Kumar as cover). The extended version, with synthetic baseline data and stakeholder needs, is in [`../02-value/README.md` §2](../02-value/README.md#2-problem-statement).

- **Problem:** Northbridge's settlement desk handles about 1,200 trade breaks a day at about 22 minutes each. About 35% are escalated and about 6% are still open after T+2. The shorter settlement cycle cuts the time available to fix them, so the same process will produce more settlement fails (penalties, funding cost, client complaints, regulatory reporting). Analysts spend most of their time reading SOPs, looking up records in several systems and writing counterparty emails, not using their judgement.
- **Who is affected:** settlement analysts and the ops team lead (workload), Head of Settlement Ops (fails and cost), compliance (four-eyes, audit), counterparties (message quality).
- **Goal:** a pilot copilot that cuts handling time and escalations on the most common breaks **without adding risk**. A human approves every outbound message and every write.
- **In scope (pilot):**
  - Triage of all six break types (classification, severity, missing fields), with an SOP-cited recommendation.
  - Read-only lookups of trade capture and SSI data.
  - Drafted counterparty messages for SSI mismatch, allocation, price/quantity and unmatched confirmation, sent only after analyst approval.
  - Approved fixes written to the Settlement Core end-of-day batch file, plus an audit trail of every decision.
- **Out of scope:**
  - Autonomous sending or writing.
  - Any API into Settlement Core.
  - Funding/borrow decisions for insufficient securities (alert only).
  - Resolving contradictory SOPs (flagged to the SOP owner).
  - Real client data in the sandbox.
  - Production rollout beyond one pilot desk.
- **Assumptions:**
  - The baseline numbers are client-stated and will be verified against ticket exports in Sprint 2.
  - Loaded analyst cost is ₹12/min (illustrative).
  - Coverage: triage covers all six break types; drafted messages cover the four routine types (SSI, allocation,
    price/quantity, unmatched confirmation: 80% of volume, M); about 10% of breaks fall back to manual (ROI base case, A).
  - Bedrock models are available in the approved region.
  - The synthetic data pack is representative.
- **Constraints:**
  - Four-eyes on every outbound counterparty message.
  - No autonomous writes to Settlement Core: batch file in at 18:00 IST, response file by 20:00 IST, no API.
  - Data stays in the approved AWS region.
  - SSI data is confidential, and account numbers never appear in logs or traces.
  - Approved AWS platforms only (Bedrock, AgentCore).
  - The pilot budget cap is set by the sponsor after seeing the cost model.
- **Success criteria:** see [success-criteria.md](success-criteria.md). Headline: ≥ 90% classification accuracy, ≤ 14 min handling time, ≤ ₹5 copilot cost per break, **0 unapproved writes**.
- **Confirmed by / date:** _Head of Settlement Ops (role-player) · pending, record at Sprint 1 review (Day 6)_
