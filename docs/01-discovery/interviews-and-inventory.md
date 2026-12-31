# Discovery interviews and system inventory (increment 1.3)

**Status:** v1 final for Sprint 1 · Owner: Client Lead (notes), AI Builder (inventory).
These notes come from the role-played interviews, Days 1–2. Every number below is what the client *said*
(not yet measured) unless it is marked otherwise.

## Interview notes

### I-1 · Head of Settlement Operations (sponsor), Day 1
- **Asked:** what success looks like; what "full automation" means; budget.
- **Heard:** about 1,200 breaks a day, about 22 min each, about 35% escalated, about 6% still open after T+2. The shorter settlement cycle leaves far less time to fix errors.
- **Surprised by:** would accept human approval *if* it is shown to cut handling time and fails. The pilot budget cap will be set only after seeing a cost model.
- **Follow-ups:** cost model (1.7) and ROI (1.6) before the budget conversation; get the penalty/funding cost of a fail.

### I-2 · Ops team lead, Day 2
- **Asked:** walk-through of an SSI break; where time goes; adoption concerns.
- **Heard:** about 55% of breaks are SSI mismatches or missing allocations, and both are fixed by checking a reference record and then emailing. SOPs contradict each other in places. Counterparty emails are free-form and often contain forwarded text.
- **Surprised by:** fears the copilot is a headcount play, but supports it as an *assistant*.
- **Follow-ups:** analysts help label the golden set; message-quality rubric for drafts.

### I-3 · Compliance officer and Information security (joint), Day 2
- **Asked:** four-eyes rules; audit trail; data handling; injection risk.
- **Heard:** four-eyes on *any* outbound counterparty message; *no autonomous writes* to Settlement Core. SSI data is **confidential**; data must stay in the approved AWS region. InfoSec is worried about SSI exposure and prompt injection through email.
- **Surprised by:** compliance will approve a draft-and-approve flow if it has a full audit trail.
- **Follow-ups:** threat model (3.6), account-number masking in logs (3.7), risk register seed ([../05-security/risk-register.md](../05-security/risk-register.md)).

### I-4 · Core settlement system owner and Enterprise architect, Day 2
- **Heard:** "We are not opening an API." Settlement Core accepts a flat file at **18:00 IST** and returns a response file by **20:00 IST**, which is already how other systems integrate. The architect is open to AgentCore if the integration pattern is standard.

## System inventory

| System | Owner | Holds | Access method | Data sensitivity | Notes |
|--------|-------|-------|---------------|------------------|-------|
| Trade capture | Trading tech | Booked trades | Read-only REST → MCP `get_trade` | Internal | Mock: `data/trades.json` |
| SSI database | Reference data team | Standing instructions per counterparty | Read-only REST → MCP `get_ssi` | **Confidential** (PII-like account numbers) | Mask account numbers at the tool boundary |
| Confirmation platform | Middle office | Counterparty confirmations, PDFs, emails | Files in S3; Textract / Bedrock extraction | Confidential (counterparty data) | Untrusted input: prompt-injection source |
| Ops wiki | Ops team lead | 40+ SOPs and runbooks | Docs in S3 → Bedrock Knowledge Base | Internal | SOPs contradict in places; need an owner per SOP |
| Settlement Core (legacy) | Core system owner | Final settlement instructions | **Batch file in at 18:00 IST, response file by 20:00 IST** | Confidential | No API; no autonomous writes |
| Ops ticketing / dashboard | Ops team lead | Break tickets, timestamps, tags, ageing | Export (CSV) | Internal | Source for baseline metrics |

## Data sensitivity inventory (seed, Trust and Eval)

| Data item | Classification | Where it may flow | Control |
|-----------|----------------|-------------------|---------|
| SSI account numbers | Confidential | Tool boundary only; never in prompts, logs, traces or emails in clear | `sdc.guardrails.redaction` masking; Bedrock Guardrails PII (3.7) |
| Counterparty names / BICs | Confidential | Prompts and drafts (needed) | Region-locked Bedrock; audit log |
| Trade economics (price, qty) | Internal | Prompts and drafts | Region-locked |
| Counterparty email bodies | Confidential, **untrusted** | Extraction step only | Treated as data, not instructions; injection tests (3.8) |
| SOP text | Internal | KB, prompts | SOP owner + versioning (poisoning risk) |
