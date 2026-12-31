# Cover-work Q&A: Nirmal Kumar, Sprint 1 (gate prep)

Expected mentor questions on the work I covered beyond Platform and DevOps, with short, honest answers and where to point.
AI-assisted (Claude Code). Rehearse these aloud; answer from the files, not from memory.

## Questions about how the work was done

| Question | Answer | Point to |
|----------|--------|----------|
| How did one person do three roles' work? | I covered the Client Lead and AI Builder seats because nobody was available, and the README flags both. I used Claude Code to draft documents and generators. I checked every number and fixed the review findings (B1, B2). | `README.md` team and owner tables; this role log |
| Did you run the seven interviews? | **No.** They are synthetic notes built from the brief's personas (§1, Appendix C), written with AI help on 31 Dec. The times in the schedule are illustrative. They still need reconciling with the Day 2 role-play notes. | `docs/01-discovery/README.md`, which is labelled SYNTHETIC |
| Who wrote the options matrix, ADR-001, cost model, success criteria and baseline, risk register and data-sensitivity inventory? | **I drafted all of them**, as cover for the empty Architect (M2) and Trust and Eval (M5) seats, with AI help. The *inputs* came from the sponsor interview (I-1): his "fewer fails, lower cost, no new risk" set the criteria weights (fixed before scoring) and the targets, and the baselines are his (S). | `options-matrix.md`, `success-criteria.md` owner lines |
| Is Rahul Joshi real? | No. He is a **fictional team member**, used as a stand-in Client Lead until L&D assigns one, and labelled as such everywhere. No review or role log should be counted as his. | README, readout slide 1 |
| Why is everything committed on 31 Dec? | The work went out as one branch at sprint close. That's my top "would change": one PR per increment from Sprint 2, now written into the README and the PR template. | `README.md` "Rules of the road"; `.github/pull_request_template.md` |

## Explaining the numbers (walk through one line each)

| Artefact | How it is built | Headline and check |
|----------|-----------------|--------------------|
| **Synthetic data pack** | `backend/scripts/generate_synthetic_data.py`: stdlib only, fixed seed `20261231`, so it is reproducible with `make data`. Break mix 28/20/17/15/11/9% (brief); handling minutes are lognormal per break (mean per break type, ~22 min overall), then split across the five steps; account numbers use the `ACCT-########` format the redaction masks. | 300 breaks, 5,000 trades, 150 counterparties; measures 22.0 min, 35% escalated, 6.3% open after T+2 |
| **ROI model v1** | `docs/02-value/roi_model.py`. Minutes saved per step: read SOP −70%, check records −50%, write email −50%, log −60% (A). Add a 2-minute approval review (A) and 10% manual fallback (A). | 7.9 min × 1,231 breaks/day × 250 days × ₹12/min = ₹2.92 cr, minus run cost ₹4.0 lakh = **₹2.87 cr net** a year; ₹1.2 cr build (A) gives **5.0 months payback** |
| **Sensitivity** | One input changed at a time. | Minutes saved halved → ₹1.08 cr, 13.3 months; 40% fallback → ₹1.90 cr. The biggest uncertainty is minutes saved per step, so measure it first. |
| **Cost per break** | `docs/03-options/cost_model.py`: tokens per step × in-region Mumbai list prices + infrastructure. | Option B $392/month ÷ 27,084 breaks = **$0.0145 ≈ ₹1.2**. Over 90% of it is the vector-store floor, not tokens. |
| **Pricing Calculator** | Entered for options B and C (Mumbai). The differences come from whole-number rates, Sonnet 5.5 in place of 5.6, and 0% cache, all reconciled in §8. | B $398.68, C $2,226.05 a month |
| **Stakeholder map** | 8 stakeholders from brief §1 plus analysts as end users; influence/interest as a Mermaid quadrant chart. | Champion = Head of Ops, gatekeeper = Compliance, sceptic = InfoSec |
| **Pain-point screen** | One row per break type plus cross-cutting pains. Each is tagged rule / RPA / workflow / RAG / agent with a one-line reason. | 4 rejected as agent candidates; only corporate actions (9%) justify an agent |

## Things to say before anyone asks

- **The eval gap:** SOP citation is 4/5. G-005, a stock split, cites the allocation SOP because there is no corporate-action SOP yet.
- **The handling-time target:** our 14.1-minute estimate is just above our own target of 14 minutes.
- **Budgets:** not deployed. The sandbox is a shared lab account, so an account-wide budget would alert on the cohort's spend. A decision is needed (see `infra/budgets/README.md`).
- **Region:** the first Converse call used an India-geo profile (Mumbai + Hyderabad) before EA and InfoSec approval. It is logged in R-07.
