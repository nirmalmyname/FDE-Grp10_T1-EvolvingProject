# ADR-001: Preferred solution option for the SDC pilot

- **Status:** accepted (Sprint 1 review)
- **Date:** Day 5–6, Sprint 1
- **Deciders (role):** Solution Architect (M2) seat, author: drafted by Nirmal Kumar (cover); Trust and Eval (M5): seat not available, review pending; Client Lead: Rahul Joshi (fictional team member) (review)

## Context

About 1,200 breaks a day; about half (48% M, synthetic tickets; ~55% S, ops lead) are SSI mismatches or missing allocations, fixed by a reference check plus an email.
Compliance requires four-eyes on every outbound message and no autonomous writes. Settlement Core takes only a batch file
(18:00 IST in, 20:00 IST response). The sponsor asked for "full automation".

## Options considered

A. Knowledge-base copilot · B. Deterministic workflow with LLM steps · C. Agent with approval gate.
Scored in [options-matrix.md](options-matrix.md) (A 3.95, B 4.20, C 3.25); costed in the
[cost model](README.md#cost-model) (A $392, B $392, C $1,795 per month).

## Decision

Build **option B** as a workflow-shaped LangGraph graph:

- Fixed node order: intake → classify → extract → retrieve SOP → lookup → propose → **approve (interrupt)** → act → log.
- Escalation on unknown type, low confidence or no SOP.
- Bounded agentic tool choice only for corporate-action breaks.
- Read-only lookups through MCP.
- Writes to Settlement Core only as an approved end-of-day batch file.

## Consequences (good, bad, what we will watch)

- **Good:** predictable and auditable, tied cheapest per break (≈ ₹1.2) with A while doing much more, and it fits the compliance draft-and-approve stance. It also meets the brief's Sprint 2 graph (2.6) and approval (2.8) increments.
- **Bad:** it handles messy breaks less flexibly, and it does not deliver the sponsor's "full automation" wish. We need to explain why human approval stays.
- **Watch:**
  - The escalation rate (SC-4) and corporate-action accuracy on golden set v1.
  - Whether the real cost per break stays ≤ ₹5.
  - A leads under cost-heavy and security-heavy weights. We deliver A's knowledge base first (2.3), so that fallback is always available.
  - Revisit this ADR at the Sprint 4 readout.
