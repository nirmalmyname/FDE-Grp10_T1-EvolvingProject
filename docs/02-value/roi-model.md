# Process map and ROI model v1 (increment 1.6)

**Status:** v1 final for Sprint 1 · Owner: Client Lead. Every input is marked **said** (client stated),
**measured** or **assumed**.

## As-is

```mermaid
flowchart LR
    A[Break raised<br/>~1,200/day] --> B[Analyst reads SOP<br/>40+ pages, wiki, mailboxes]
    B --> C[Checks trade capture + SSI DB<br/>swivel-chair]
    C --> D[Writes counterparty email]
    D --> E{Fixed?}
    E -->|no, ~35%| F[Escalate to senior / compliance]
    E -->|yes| G[Key fix into batch for Settlement Core<br/>18:00 IST cut-off]
    F --> G
```

## To-be

```mermaid
flowchart LR
    A[Break raised] --> B[Copilot: classify + extract]
    B --> C[Cited SOP + read-only trade/SSI lookup]
    C --> D[Proposal + draft message]
    D --> E{Analyst approves?<br/>four-eyes}
    E -->|approve / edit| F[Send message / append to batch file]
    E -->|reject| G[Analyst handles manually]
    B -->|low confidence / unknown| H[Escalate to human]
    F --> I[Audit log + trace]
    G --> I
    H --> I
```

What changes: the analyst stops searching and re-keying, and spends their time reviewing and deciding. Approval stays with a human.

## ROI model v1

| Input | Value | Kind | Source |
|-------|-------|------|--------|
| Breaks per day | 1,200 | said | Ops dashboard (brief §1) |
| Working days per year | 250 | assumed | Day 3 worked model |
| Minutes per break today | 22 | said | Ticket timestamps |
| Coverage (breaks the copilot helps) | 60% | assumed | SSI + allocation + price/qty ≈ 65% of mix, minus messy cases |
| Minutes saved per covered break | 13 (22 → 9) | assumed | To measure in Sprint 4 pilot run |
| Average minutes saved per break | 0.6 × 13 = **7.8** | derived | |
| Loaded analyst cost | ₹12/min | said (illustrative) | Facilitator fact |
| Copilot run cost | US$1,177/month ≈ ₹1.2M/yr (₹85/US$) | assumed | [token-cost-model.md](token-cost-model.md), option B |
| Build cost (pilot) | ₹12M one-time | assumed | Placeholder, to replace with team effort estimate |

| Result | Formula | Value |
|--------|---------|-------|
| Gross benefit (capacity) | 7.8 min × 1,200 × 250 × ₹12 | **₹28.1M/yr** |
| Run cost | 1,177 × 12 × ₹85 | ₹1.2M/yr |
| **Net benefit** | 28.1 − 1.2 | **₹26.9M/yr** |
| Payback | 12 / 26.9 | 0.45 yr ≈ **5.4 months** |
| ROI year 1 | (26.9 − 12) / 12 | **124%** |
| Capacity released | 7.8 × 1,200 / 60 | ≈ 156 analyst-hours/day (≈ 19 FTE) |

**Time is not cash.** The ₹28.1M is released capacity. It becomes cash only if it absorbs volume growth from the shorter cycle or replaces overtime/contractors. Loss avoided from fewer settlement fails (penalties, funding cost) is **not counted yet**. We need the fail cost from the sponsor (follow-up from I-1).

**Sensitivity line** (change one input at a time):

| Change | Base | Low case | Net benefit | Payback | ROI yr 1 |
|--------|------|----------|-------------|---------|----------|
| Base case | n/a | n/a | ₹26.9M | 5.4 mo | 124% |
| Coverage | 60% | 40% (saves 5.2 min) | ₹17.5M | 8.2 mo | 46% |
| Minutes saved at 50% of estimate | 7.8 | 3.9 min | ₹12.8M | 11.2 mo | 7% |
| Build cost | ₹12M | ₹20M | ₹26.9M | 8.9 mo | 34% |

The input that matters most is **minutes saved per break**, so it is the first thing to measure in the pilot.
Even at half the estimate the pilot pays back within a year.
