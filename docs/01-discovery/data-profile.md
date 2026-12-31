# Data profile and feasibility spike log (AI Builder, Sprint 1)

**Status:** v1 final for Sprint 1. Profiles the starter sample in `data/`. Re-run when the synthetic data pack
(brief Appendix B: 300 tickets, 5,000 trades, 150 counterparties, 40 SOPs, 120 emails) is loaded.

## Data profile (starter sample)

| Dataset | File | Records | Fields | Observations |
|---------|------|---------|--------|--------------|
| Breaks | `data/breaks.json` | 5 | break_id, trade_id, counterparty_id, description, raised_at, status | One each of SSI, allocation, price, unmatched confirmation and corporate action. **No insufficient-securities break.** Free-text description only, with no structured mismatch fields. |
| Trades | `data/trades.json` | 5 | trade_id, counterparty, instrument, asset_class, side, qty, price, ccy, trade/settle date | 1:1 with breaks; asset classes are bond/equity/etf |
| SSI | `data/ssi.json` | 3 counterparties | counterparty, custodian, BIC, **account_number**, ccy | **Confidential.** Account numbers are masked at the tool boundary (`sdc.guardrails.redaction`). |
| SOPs | `data/sops/*.md` | 4 docs (≈ 300 words) | `## n. Section` headings → chunks | SOP-001 SSI, -002 allocation, -003 price/qty, -099 general. Unmatched confirmation and corporate action have **one paragraph each** in SOP-099. **No SOP for insufficient securities.** |

**Gaps to close in Sprint 2:**
1. Grow breaks to ≥ 20 (needed for 2.1) and ≥ 10 end-to-end (2.6), covering all six types.
2. Add SOPs for corporate actions and insufficient securities, plus at least one deliberately contradictory SOP.
3. Add sample counterparty emails, including one with an injection attempt.

## Spike log

| # | Date | Question | What we did | Result | Decision |
|---|------|----------|-------------|--------|----------|
| S-1 | Day 3 | Does the sandbox reach Bedrock Converse? | `make smoke` (`backend/scripts/converse_smoke.py`) | _Seat holder to record model id, latency and tokens in/out here_ | Increment 1.0 evidence |
| S-2 | Day 4 | Can the skeleton triage and pause for approval offline? | `make eval` (FakeLLM, local keyword retriever) on 5 golden cases | break_type 5/5, tools 5/5, approval_gate 5/5, **sop_hit 4/5** | Approval gate holds. Sprint 2 builds on this graph. |
| S-3 | Day 4 | Why does G-005 (corporate action) miss its SOP? | Inspected local retriever hits | The corporate-action guidance is one short paragraph in SOP-099 §3. Keyword overlap ranks other SOPs higher. | Add a dedicated corporate-action SOP. Fix retrieval in 2.3/2.5 and re-measure. |
| S-4 | Day 4 | Do account numbers leak? | `pytest tests/test_redaction.py`, SSI via `get_ssi` | Masked at the tool boundary | Keep. Add Bedrock Guardrails PII in 3.7. |
