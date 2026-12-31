# Token and cost model (increment 1.7)

Acceptance: tokens per break estimated by step; two AWS options costed in the Pricing Calculator.

**Status:** v1 final for Sprint 1 · Owner: Solution Architect. **All prices are Day 4 teaching numbers and
placeholders.** Replace them from the AWS Pricing Calculator (approved region) and paste the links below.

## Assumptions

| Input | Value | Source |
|-------|-------|--------|
| Volume | 1,200 breaks/day × 22 days = 26,400 breaks/month | Brief baseline |
| Small model | US$0.50 in / US$2.00 out per 1M tokens | Teaching number (replace from calculator) |
| Large model | US$3.00 in / US$15.00 out per 1M tokens | Teaching number (replace from calculator) |
| Vector store / KB floor | US$500/month | Placeholder |
| Exchange rate | ₹85 / US$ | Assumed |

## Tokens per break by step: option B (preferred, workflow-shaped graph)

| Step | Model | Input tokens | Output tokens | Share of breaks | Cost per break |
|------|-------|--------------|---------------|-----------------|----------------|
| Classify (triage, JSON) | small | 1,500 | 50 | 100% | $0.00085 |
| Extract (email/PDF fields) | small | 2,000 | 200 | 30% | $0.00042 |
| Retrieve SOP (KB) | n/a (vector query) | n/a | n/a | 100% | in floor |
| Answer / propose with SOP context | large | 4,000 | 400 | 100% | $0.01800 |
| Draft counterparty message | large | 1,800 | 350 | 60% | $0.00639 |
| **Total (variable)** | | | | | **$0.0257 ≈ ₹2.2** |

Monthly: 26,400 × $0.0257 = $677 tokens + $500 floor = **$1,177/month**. That is **$0.045 ≈ ₹3.8 per break** including the floor, against SC-3 ≤ ₹5.
For comparison, the analyst cost of one break today is 22 min × ₹12 = ₹264.

## Options costed

| Option | Variable cost per break | Monthly cost | Pricing Calculator link | Main drivers |
|--------|------------------------|--------------|-------------------------|--------------|
| A. KB copilot (3 questions × 80% of breaks, 3,500 in / 300 out, large) | $0.036 | $950 + $500 = **$1,450** | _paste link_ | Large-model input tokens; vector floor |
| B. Deterministic workflow (table above) | $0.026 | $677 + $500 = **$1,177** | _paste link_ | Answer step on the large model; retrieved-context size |
| C. Agent with approval gate (≈ 3 tool-calling turns × 5,000 in / 300 out large + classify + draft) | ≈ $0.066 | ≈ $1,750 + $500 + AgentCore runtime (TBC) ≈ **$2,250+** | _optional_ | Loop turns and growing context; runtime |

## Sensitivity (option B, one change at a time)

| Change | Effect per month | New total |
|--------|------------------|-----------|
| Base case | n/a | $1,177 |
| Classify on the large model | +$116 | $1,293 |
| Retrieved text doubles (answer input 8,000) | +$317 | $1,494 |
| Cache a 2,000-token prompt prefix | ≈ −$143 | $1,034 |
| 30% of calls move to batch inference | ≈ −$100 | $1,077 |
| Twice the volume | +$677 | $1,854 |

## Open (not yet measured)

- Real token counts per step: log them from the first Converse calls (2.1, `TriageResult` usage logging).
- The real KB/vector-store floor (OpenSearch Serverless vs S3 Vectors, decided in 2.3).
- AgentCore Runtime and Langfuse hosting costs (Sprint 3/4).
