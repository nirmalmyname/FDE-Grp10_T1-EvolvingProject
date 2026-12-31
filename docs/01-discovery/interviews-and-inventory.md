# Discovery interviews and system inventory (increment 1.3)

**Status:** v1 final for Sprint 1 · Interviews and notes: Nirmal Kumar (Platform and DevOps); inventory: AI Builder.
These notes come from the role-played interviews, Days 1–2. Every number below is what the client *said*
(not yet measured) unless it is marked otherwise.

## Interview notes

The full synthetic notes for all seven stakeholders (I-1 to I-7) are in [README.md](README.md#discovery-interview-notes-increment-13---synthetic).
They use the Day 2 live-notes format: interview arc, FACTS / ASSUMED / UNKNOWN / QUOTES / PEOPLE, and S/M/A tags on every number.
Those notes also hold the cross-interview synthesis, the tensions to resolve and the numbers ledger.

## System inventory

| System | Owner | Holds | Access method | Data sensitivity | Notes |
|--------|-------|-------|---------------|------------------|-------|
| Trade capture | Trading tech | Booked trades | Read-only REST → MCP `get_trade` | Internal | Mock: `data/trades.json` |
| SSI database | Reference data team | Standing instructions per counterparty | Read-only REST → MCP `get_ssi` | **Confidential** (PII-like account numbers) | Mask account numbers at the tool boundary |
| Confirmation platform | Middle office | Counterparty confirmations, PDFs, emails | Files in S3; Textract / Bedrock extraction | Confidential (counterparty data) | Untrusted input: prompt-injection source |
| Ops wiki | Ops team lead | 40+ SOPs and runbooks | Docs in S3 → Bedrock Knowledge Base | Internal | SOPs contradict in places; need an owner per SOP |
| Settlement Core (legacy) | Core system owner | Final settlement instructions | **Batch file in at 18:00 IST, response file by 20:00 IST** | Confidential | No API; no autonomous writes; whole-file reject, control total required (I-6) |
| Ops ticketing / dashboard | Ops team lead | Break tickets, timestamps, tags, ageing | Export (CSV) | Internal | Source for baseline metrics |

## Data sensitivity inventory (seed, Trust and Eval)

Owner: Trust and Eval (M5) seat; drafted by Nirmal Kumar (cover).

| Data item | Classification | Where it may flow | Control |
|-----------|----------------|-------------------|---------|
| SSI account numbers | Confidential | Tool boundary only; never in prompts, logs, traces or emails in clear | `sdc.guardrails.redaction` masking; Bedrock Guardrails PII (3.7) |
| Counterparty names / BICs | Confidential | Prompts and drafts (needed) | Region-locked Bedrock; audit log |
| Trade economics (price, qty) | Internal | Prompts and drafts | Region-locked |
| Counterparty email bodies | Confidential, **untrusted** | Extraction step only | Treated as data, not instructions; injection tests (3.8) |
| SOP text | Internal | KB, prompts | SOP owner + versioning (poisoning risk) |
