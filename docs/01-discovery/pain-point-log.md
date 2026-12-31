# Pain-point log and "is it an agent?" screen (increment 1.2)

Acceptance: every pain point tagged rule / RPA / workflow / RAG / agent with one line of why; at least 2 explicitly rejected as agent candidates.

**Status:** v1 final for Sprint 1 · Owner: Client Lead (Rahul Joshi (fictional team member); drafted by Nirmal Kumar as cover) · Sources: brief §1 baseline and break mix, synthetic role-played interviews (I-1 to I-7 in [README.md](README.md#discovery-interview-notes-increment-13---synthetic)).

| ID | Pain point | Break type (share) | Source | Tag | Why (one line) | Agent candidate? |
|----|-----------|--------------------|--------|-----|----------------|------------------|
| PP-01 | Analyst compares our SSI with the counterparty's by hand across two systems, then writes an email | SSI mismatch (28%) | I-2, brief | **Workflow + LLM drafting, human approval** | The lookup and compare are deterministic. The LLM adds value only in drafting the message. | **No**: a fixed workflow is enough |
| PP-02 | Block trade not split across accounts; analyst re-keys allocations | Missing/wrong allocation (20%) | I-2, brief | **Rule** | Allocation logic is deterministic. A rule engine is cheaper and auditable. | **No** (rejected) |
| PP-03 | Confirmed price/quantity differs from booked; analyst works out which side is wrong | Price/quantity mismatch (17%) | I-2, brief | **Rule + LLM explanation** | The comparison is a rule. The LLM explains the difference and drafts the query. | **No** (rejected) |
| PP-04 | Repeated chasing of counterparties that have not affirmed | Unmatched confirmation (15%) | I-2, brief | **RPA / workflow chase** | Repetitive timed follow-up. The SOP-099 §2 14:00 IST escalation is a timer, not reasoning. | **No** (rejected) |
| PP-05 | Analyst must read a corporate-action notice and recompute entitlement on a pending trade | Corporate-action impact (9%) | I-2, brief | **RAG-heavy agent** | Unstructured notices plus SOP interpretation, with variable steps. This is where tool choice pays off. | **Yes**, bounded, with approval |
| PP-06 | Seller lacks stock on settlement date; funding/borrow decision needed | Insufficient securities (11%) | I-1, brief | **Deterministic alert, human decision** | Funding and borrow are commercial decisions that stay with a human. | **No** (rejected) |
| PP-07 | Knowledge is spread over 40+ SOP pages, tribal knowledge and shared mailboxes, and SOPs sometimes contradict each other | All | I-2, brief | **RAG** | Cited answers from the SOPs; contradictions are flagged for an owner, not resolved by the model. | No: RAG only |
| PP-08 | Free-form counterparty emails with forwarded text need key fields pulled out | All, esp. SSI and price | I-2, I-5, brief | **LLM extraction (workflow step)** | Bedrock/Textract extraction into a schema. It is one step, not an agent loop. | No |
| PP-09 | Any outbound message needs four-eyes, and the audit trail is assembled by hand | All | I-3 | **Workflow (approval gate + audit log)** | Approval is a control, so it must be deterministic and never left to the model. | No |
| PP-10 | Fixes that reach Settlement Core are keyed manually before the 18:00 IST cut-off | SSI, allocation | I-6, brief App. C | **Workflow (batch file)** | The core has no API. An approved end-of-day batch file is the standard pattern. | No: no autonomous writes |

**Conclusion for the sponsor:** about half of breaks (SSI + allocation: 48% measured on 300 synthetic tickets (M) vs about 55% estimated by the ops lead (S); verify against ticket tags in Sprint 2) are fixed by checking a reference record and emailing, which needs a workflow, not an agent. Only corporate-action breaks (about 9%) and messy email intake justify agentic behaviour, and even those go through human approval. This shaped the preferred option in [../03-options/options-matrix.md](../03-options/options-matrix.md).
