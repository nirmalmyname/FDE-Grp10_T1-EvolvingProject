# Sprint 1 executive readout (10 minutes)

Source for `sprint1-executive-readout.pptx`; regenerate with `uv run --with python-pptx python docs/03-options/readout/build_deck.py`. Synthetic data only.

## 1. Settlement Desk Copilot

Sprint 1 readout to the Head of Settlement Operations  
Group 10, Team 1: Rahul Joshi (fictional team member), Client Lead · Nirmal Kumar (Platform & DevOps)  
Discover · frame · value · options  |  Synthetic data only

> Speaker notes: 0:00-0:30. Presenter: Rahul Joshi (fictional team member), Client Lead. Purpose: agree the problem, the value case and the recommended option, and get five decisions from you at the end.

## 2. The desk is running out of time to fix breaks

| Breaks per day | Handling time per break | Escalated | Still open after T+2 |
|---|---|---|---|
| **1,200** (up to 1,600 at month-end) | **22 min** (ticket timestamps) | **35%** (to senior or compliance) | **6%** (ageing report) |

- The shorter settlement cycle roughly halves the time available to fix a break, with no new headcount this year
- About half of breaks (SSI 28% + allocation 20% = 48%, M; the ops lead estimates 55%, S) are fixed the same way: check a reference record, then email
- Analysts spend their time searching SOPs, swivel-chairing two systems and writing emails, not judging
- The headline numbers above are said by the client (S), not yet measured. We verify them against ticket exports in Sprint 2

> Speaker notes: 0:30-1:30. Lead with the sponsor's own numbers. Stress they are client-stated (S) and we will measure them. Quote: 'Analysts would not touch routine breaks.'

## 3. What we heard from seven stakeholders

| Stakeholder | Stance | What they need to say yes |
|---|---|---|
| Head of Settlement Ops | Champion | Fewer fails and lower cost; will accept approval if it cuts time |
| Ops team lead | Cautious | Tool searches and drafts; analysts press send. Not a headcount play |
| Compliance officer | Gatekeeper | Four-eyes on every message; reconstruct every decision |
| Enterprise architect | Neutral | Approved platforms (Bedrock, AgentCore) and standard patterns |
| Information security | Sceptic | No SSI exposure; tested defence against email prompt injection |
| Core system owner | Protective | No API: batch file 18:00 in, 20:00 out, like any other feeder |
| Counterparty ops | External | One trade, both references, the ask, in five lines |

> Speaker notes: 1:30-2:30. Seven interviews (Nirmal Kumar, Platform & DevOps). The constraints are not negotiable: four-eyes, no autonomous writes, data stays in region, batch only.

## 4. Not every break needs an agent

| Break type | Share | Best fit | Agent? |
|---|---|---|---|
| SSI mismatch | 28% | Workflow + LLM drafting, human approval | No |
| Missing / wrong allocation | 20% | Rule | No |
| Price or quantity mismatch | 17% | Rule + LLM explanation | No |
| Unmatched confirmation | 15% | RPA / workflow chase | No |
| Insufficient securities | 11% | Deterministic alert, human decision | No |
| Corporate-action impact | 9% | RAG-heavy agent, bounded, with approval | Yes |

- 'Full automation' answered with evidence: 91% of breaks need a workflow or a rule, not an agent. A human approves every send

> Speaker notes: 2:30-3:30. This is the 'when not to use an agent' slide. The sponsor's full-automation wish becomes: automate the searching and drafting, keep the decision human.

## 5. Problem statement

**In scope (8-week pilot, one desk)**

- Triage all six break types with an SOP-cited recommendation
- Read-only trade and SSI lookups
- Drafted messages for the four routine types (80% of volume), sent only after analyst approval
- Approved fixes into the 18:00 IST batch file; full audit trail

**Out of scope and constraints**

- No autonomous sends or writes; no API into Settlement Core
- No funding or borrow decisions (alert only)
- Four-eyes on every outbound message
- Data stays in the approved region; SSI is confidential; no account numbers in logs

> Speaker notes: 3:30-4:15. Ask the sponsor to confirm the problem statement. Record sign-off in docs/01-discovery/problem-statement.md.

## 6. How we will measure success

| Metric | Baseline | Pilot target | How measured |
|---|---|---|---|
| Break-type accuracy | n/a | ≥ 90% | Golden set v1 (40 cases), CI gate |
| Handling time per break | 22 min (S) | ≤ 14 min | Ticket timestamps, pilot vs control |
| Copilot cost per break | n/a | ≤ ₹5 | Tokens × price + infra floor |
| Escalation rate | 35% (S) | ≤ 25% | Ticket tags |
| Open after T+2 | 6% (S) | ≤ 4% | Ageing report |
| Unapproved writes or sends | n/a | 0 (hard gate) | Audit log; eval approval_gate |

- Offline eval today (M, 5 golden cases, offline FakeLLM): break type 5/5, tools 5/5, approval gate 5/5, SOP citation 4/5. G-005 (stock split) cites the allocation SOP: no corporate-action SOP yet. Fix in Sprint 2 (2.3, 2.5)

> Speaker notes: 4:15-5:00. Safety is a hard gate: one unapproved write fails the pilot regardless of the other numbers. Say the eval gap before anyone asks: one of five cases cites the wrong SOP, and it is the judgement-heavy corporate-action type.

## 7. To-be: the copilot drafts, the analyst decides

Break raised → Classify + extract → Cited SOP + read-only lookups → Proposal + draft → **Analyst approves (four-eyes)** → Send / batch file → Audit log

- Low confidence, unknown type or no SOP found → escalate to a human, never guess
- Approve, edit or reject: the graph really pauses (LangGraph interrupt) until an analyst acts
- Settlement Core gets an approved, validated batch file at 18:00 IST. No API, no autonomous writes

> Speaker notes: 5:00-5:45. The approval step is the control compliance asked for. Everything left of it is assistive; nothing right of it happens without a person.

## 8. Value: about 160 analyst-hours a day given back

| Net benefit per year (capacity) | Payback | ROI, year 1 |
|---|---|---|
| **₹2.87 cr** (7.9 min saved × 1,231 breaks/day) | **5.0 months** (on ₹1.2 crore build (assumed)) | **139%** (run cost ₹4 lakh/yr) |

| Sensitivity: one change at a time | Net / yr | Payback | ROI yr 1 |
|---|---|---|---|
| Base case (22.0 → 14.1 min per break, 10% manual fallback) | ₹2.87 cr | 5.0 mo | 139% |
| Minutes removed per step halved | ₹1.08 cr | 13.3 mo | −10% |
| 40% of breaks fall back to manual | ₹1.90 cr | 7.6 mo | 58% |
| Build cost ₹2.0 crore | ₹2.87 cr | 8.4 mo | 43% |

> Speaker notes: 5:45-6:45. Measured on the synthetic pack (300 tickets, 22 days of KPIs). Time is capacity, not cash, until it absorbs growth or replaces overtime. Fewer escalations (+₹92 lakh) and fails avoided (+₹52 lakh) are not counted. The biggest uncertainty is minutes removed per step: measure it first.

## 9. Cost: about ₹1.2 per break, all-in

| Copilot cost per break, option B | Monthly run cost, option B | Largest cost driver (A and B) |
|---|---|---|
| **₹1.2** (vs ₹267 of analyst time today) | **$392** (27,084 breaks, Mumbai region) | **92%** (vector-store floor, not tokens) |

| Option | Model tokens / break | Per month | Main driver |
|---|---|---|---|
| A. Knowledge-base copilot | $0.0011 | $392 | Vector-store floor |
| B. Deterministic workflow | $0.0006 | $392 | Vector-store floor |
| C. Agent with approval gate | $0.0526 | $1,795 | Reasoning tokens (> 50%) |

- AWS Pricing Calculator (Mumbai) confirms it: B $398.68/month, C $2,226/month (no caching entered). C is ≈ ₹5.6 per break, over the ₹5 target unless thinking is off

> Speaker notes: 6:45-7:45. Cost is not the constraint; control is. A and B cost the same, but B does much more. Ask for the pilot budget cap now that the cost model exists.

## 10. Recommendation: option B, workflow + approval gate

| Criterion (weight) | A. KB copilot | B. Workflow | C. Agent |
|---|---|---|---|
| Fit to success criteria (30%) | 2 | 4 | 5 |
| Cost per break (20%) | 5 | 5 | 2 |
| Feasibility (20%) | 5 | 4 | 3 |
| Adoption (15%) | 4 | 4 | 3 |
| Security / control (15%) | 5 | 4 | 2 |
| Weighted total | 3.95 | 4.20 | 3.25 |

- B leads on base and fit-heavy weights; A leads if cost or security dominate. A is a subset of B, so we ship the KB first
- Choose differently: A if drafting outbound is vetoed; C more widely if corporate actions or messy emails exceed ~9% or B escalates > 25%

> Speaker notes: 7:45-8:45. Scores were set alone, then agreed; weights were fixed before scoring. Most of the 7.9 minutes saved come from steps A does not touch. Agentic tool choice only in a bounded corporate-action branch.

## 11. Risks and controls

| Risk | Control |
|---|---|
| Prompt injection through a counterparty email | Email treated as data; Bedrock Guardrails; red-team set; approval gate |
| Wrong SSI written into the batch file | Approval before every write; batch validation and control total |
| Account numbers in logs or traces | Masked at the tool boundary; redacting logs; PII guardrail |
| Analysts rubber-stamp approvals | Show diffs and citations; sample QA of approved drafts |
| Data leaves the approved region | Calculator offered only cross-region routes: confirm in-region models before build |
| Baseline numbers are wrong | Verify against ticket exports before the Sprint 4 readout |

> Speaker notes: 8:45-9:30. Full register: docs/05-security/risk-register.md (12 risks with owners).

## 12. Decisions we need today, and what happens next

**Decisions from you**

- Confirm the problem statement and success criteria
- Set the pilot budget cap (model: $392/month run cost)
- Sponsor a written four-eyes interpretation from compliance
- Introduce us to finance for the cost of a settlement fail
- Back in-region model hosting (no cross-region routes)

**Sprint 2 (Days 7-11): build**

- Structured triage call, 100% valid JSON on 20 breaks
- SOP knowledge base with cited answers
- LangGraph agent with MCP tools, end to end on 10 breaks
- Human approval step demoed to the ops lead and compliance

> Speaker notes: 9:30-10:00. Close with the three-sentence playback and the asks. Thank the sponsor.

## 13. Backup: likely questions from the sponsor

| If they ask | Answer in one line |
|---|---|
| Why not full automation? | 91% of breaks need a rule or a workflow; compliance requires four-eyes on every send |
| Are these real interview notes? | Synthetic, built from the brief; to be reconciled with the Day 2 role-play notes |
| You miss your own 14-minute target | 14.1 min is the honest estimate; minutes per step is the first pilot measure |
| Why does the calculator differ? | Whole-number rates, no caching entered, Sonnet 5.5: all reconciled in §8 |
| Does data leave Mumbai? | Not by design; R-07 blocks any cross-region route without approval |
| Do you pass your own evals? | Not fully: SOP citation 4/5. The stock-split case cites the wrong SOP; corporate-action SOP due in Sprint 2 |
| What does it cost to run? | About $400 a month for option B, ≈ ₹1.2 per break vs ₹267 of analyst time |

> Speaker notes: Backup only, outside the 10 minutes. Use when the sponsor or panel raises an objection.
