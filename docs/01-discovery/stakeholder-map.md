# Stakeholder map v1 (increment 1.1)

Acceptance: at least 7 stakeholders, incl. a champion, a sceptic and a gatekeeper; influence/interest grid; interview plan per person.

**Status:** v1 final for Sprint 1 · Owner: Client Lead (Rahul Joshi (fictional team member); drafted by Nirmal Kumar as cover) · Source: project brief §1 + synthetic role-played interviews
(I-1 to I-7 in [README.md](README.md#discovery-interview-notes-increment-13---synthetic)).

| # | Stakeholder | Cares about | Stance | Influence | Interest | Interview plan (when · 3 key questions) |
|---|-------------|-------------|--------|-----------|----------|------------------------------------------|
| 1 | Head of Settlement Operations (sponsor) | Fewer fails, lower cost per break, no new risk | **Champion** (asks for "full automation") | H | H | Day 1–2 · What would make the pilot a success in 90 days? Which fails cost most today? Would human approval be acceptable if handling time and fails drop? |
| 2 | Ops team lead | Analysts stay in control; quality of counterparty messages | Cautious, worried about adoption | M | H | Day 1–2 · Walk us through clearing an SSI break end to end. Where do analysts lose time? What would make your analysts *not* use a copilot? |
| 3 | Compliance officer | Four-eyes on outbound messages; audit trail | **Gatekeeper** | H | M | Day 2 · What must an audit trail contain? Is draft-and-approve acceptable for four-eyes? Which actions must never be automated? |
| 4 | Enterprise architect | Approved platforms; standard integration pattern | Neutral | M | M | Day 2 · Which platforms are approved for AI workloads? What integration patterns are standard? How are new services reviewed? |
| 5 | Information security | Data classification, access, prompt injection | **Sceptic** | H | M | Day 2 · Where may SSI data go and who may see it? What is your concern about free-form counterparty email? What logging is allowed for confidential data? |
| 6 | Core settlement system owner | Nothing writes into the core without control | Protective (blocker if ignored) | H | L | Day 2 · How do other systems integrate today? What are the batch cut-off and response times? What validation runs on the inbound file? |
| 7 | Counterparty operations (external) | Clear, correct, polite messages | Not in the room; affected by outputs | L | M | Proxy via ops team lead · Which message formats get the fastest reply? What causes back-and-forth? What tone/content is unacceptable? |
| 8 | Settlement analysts (end users) | Less swivel-chair work; keep judgement | Mixed; fear headcount play | L | H | Day 2 (shadow 2 analysts) · Which break type is most tedious? What do you check that the SOP doesn't say? What would you never trust a tool to do? |

## Influence / interest grid

```mermaid
quadrantChart
    title Influence vs interest
    x-axis Low interest --> High interest
    y-axis Low influence --> High influence
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    "Head of Ops": [0.9, 0.9]
    "Compliance": [0.6, 0.85]
    "InfoSec": [0.55, 0.8]
    "Core system owner": [0.3, 0.75]
    "Enterprise architect": [0.5, 0.55]
    "Ops team lead": [0.85, 0.55]
    "Analysts": [0.9, 0.25]
    "Counterparty ops": [0.55, 0.15]
```

## Engagement notes

- **Manage closely:** sponsor, compliance, infosec. Compliance and infosec can each stop the pilot, so we brief them before every sprint review.
- **Keep satisfied:** core system owner. We commit to *no API* and *no autonomous writes*, and we use the existing batch-file pattern.
- **Keep informed:** ops team lead and analysts. Position the copilot as an assistant (capacity, not headcount) and involve them in golden-set labelling.
- **Sponsor tension:** the "full automation" ask is answered with evidence for where an agent is *not* needed (see [pain-point-log.md](pain-point-log.md)).
