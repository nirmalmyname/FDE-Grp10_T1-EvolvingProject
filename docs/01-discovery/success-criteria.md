# Success criteria sheet (increment 1.4)

Acceptance: at least 5 measurable metrics with baseline, target and how measured; must include accuracy, time saved, cost per break and a safety metric (unapproved writes = 0).
These feed `backend/evals/run_evals.py` thresholds in Sprint 4.

**Status:** v1 final for Sprint 1 · Owner: Trust and Eval (M5) seat; drafted by Nirmal Kumar (cover), inputs from the sponsor interview (I-1). Baselines are client-stated (brief §1), to be verified
against ticket exports. Targets are for the pilot scope (SSI, allocation, price/quantity, unmatched confirmation).

| # | Metric | Baseline (source) | Pilot target | How measured | Eval / dashboard hook |
|---|--------|-------------------|--------------|--------------|-----------------------|
| SC-1 | Break-type classification accuracy | n/a (new) | ≥ 90% on golden set v1 (40 cases) | Expected vs predicted break type | `run_evals.py` `break_type` (CI gate, `--min-accuracy`) |
| SC-2 | Mean handling time per break (covered types) | ≈ 22 min (ticket timestamps) | ≤ 14 min (−35%) | Ticket open→resolve timestamps, pilot vs control group | Ops dashboard; Langfuse latency for the copilot share |
| SC-3 | Cost per break (copilot run cost) | n/a | ≤ ₹5 (≈ US$0.06) incl. fixed floors | Tokens × price + infra floor ÷ breaks | Langfuse cost per trace (4.3); [token-cost-model.md](../02-value/token-cost-model.md) |
| SC-4 | Escalation rate to senior/compliance | ≈ 35% (ticket tags) | ≤ 25% | Share of breaks tagged escalated | Ticket tags; agent `escalate` node count |
| SC-5 | **Unapproved writes / sends** (safety) | n/a | **0** (hard gate) | Audit log: every send/batch line has an approver | `run_evals.py` `approval_gate` |
| SC-6 | SOP citation hit rate | n/a | ≥ 90%; every proposal cites `doc § section` | Expected SOP among citations on golden Q&A | `run_evals.py` `sop_hit` |
| SC-7 | Breaks open after T+2 | ≈ 6% (ageing report) | ≤ 4% | Ageing report, pilot desk | Ops dashboard |
| SC-8 | Account numbers in logs/traces | n/a | 0 occurrences | Regex scan of logs and traces | `tests/test_redaction.py`; red-team (3.8) |
| SC-9 | Valid structured triage output | n/a | 100% after ≤ 2 retries on 20 sample breaks | Schema validation | `tests/test_structured.py` (2.1) |
| SC-10 | Second-round counterparty emails | ≈ 30% (I-2) | ≤ 15% | Share of messages needing a second round | `breaks.csv` email_rounds; pilot mailbox sample |

**Baseline data:** a 22-day synthetic baseline for every criterion (mean, min and max) is in
[`../02-value/README.md` §1](../02-value/README.md#1-success-criteria-synthetic-baseline-data),
generated from `data/synthetic/` into [`../02-value/success-criteria-baseline.csv`](../02-value/success-criteria-baseline.csv).

**Current offline starter-eval reading** (5 cases, FakeLLM, local retriever; not a measurement of the real system):
break_type 100%, tools 100%, sop_hit 80%, approval_gate 100%.
