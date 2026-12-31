# Options trade-off matrix (increment 1.8)

Score 1-5 (5 = best). Weights must add to 100%.

**Status:** v1 **final** for Sprint 1 · Owner: Solution Architect. The weights were set *before* scoring, from the sponsor's
priorities and the success criteria. Each member scored alone first, then the team agreed these scores together.

| Criterion | Weight | A. KB copilot | B. Deterministic workflow | C. Agent with approval gate |
|-----------|--------|---------------|---------------------------|-----------------------------|
| Fit to success criteria | 30% | 2 | 4 | 5 |
| Cost per break | 20% | 4 | 5 | 2 |
| Feasibility | 20% | 5 | 4 | 3 |
| Adoption | 15% | 4 | 4 | 3 |
| Security / control | 15% | 5 | 4 | 2 |
| **Weighted total** | 100% | **3.75** | **4.20** | **3.25** |

## Evidence behind each score

| Criterion | A | B | C |
|-----------|---|---|---|
| Fit | Helps only the "read the SOP" step. No drafting or lookups, so it moves SC-2 and SC-4 little. | Classifies, cites, looks up and drafts for the ~55% SSI/allocation majority (PP-01, PP-02). Weak on corporate actions. | Handles messy emails and corporate actions (PP-05, PP-08) as well. |
| Cost | $1,450/mo, $0.036 variable ([token model](../02-value/token-cost-model.md)) | $1,177/mo, $0.026 variable (cheapest) | ≈ $2,250+/mo plus runtime |
| Feasibility | KB only; done in Sprint 2 | Skeleton graph already runs 5 golden cases offline (spike S-2) | Tool choice, step budget, MCP and AgentCore add work and risk in our timeframe |
| Adoption | Low disruption, but analysts still do the swivel-chair work | Draft-and-approve matches what compliance said it would accept (I-3) and keeps analysts in control (I-2) | Harder to explain variable paths to the ops lead and compliance |
| Security | Read-only; no outbound | Narrow fixed tools; approval interrupt before every send/write; batch file only | Larger attack surface: injection via email can steer tool use (excessive agency) |

## Does the ranking survive other weights?

| Weights (fit, cost, feas, adopt, sec) | A | B | C | Leader |
|---------------------------------------|---|---|---|--------|
| Base: 30, 20, 20, 15, 15 | 3.75 | 4.20 | 3.25 | **B** |
| Fit-heavy: 40, 10, 20, 15, 15 | 3.55 | 4.10 | 3.55 | **B** |
| Cost-heavy: 10, 40, 20, 15, 15 | 4.15 | 4.40 | 2.65 | **B** |
| Security-heavy: 15, 15, 20, 15, 35 | **4.25** | 4.15 | 2.80 | **A**, narrowly |

B leads under every weighting except security-heavy, where A edges ahead by 0.10. That margin is effectively a tie.

**Preferred option: B, a deterministic workflow with LLM steps and a human approval gate.** We build it as a
*workflow-shaped* LangGraph graph: a fixed node order, with the LLM used only to classify, extract and draft, and an
`interrupt()` before any send or batch write. Agentic tool choice (option C behaviour) is allowed only
inside a bounded branch for corporate-action breaks (about 9%), under the same approval gate and step budget. This is
the graph in `backend/src/sdc/agent/graph.py`. See [ADR-001](adr-001-preferred-option.md).

**When we would choose differently:**

- **Choose A** if infosec or compliance vetoes LLM-drafted outbound messages, or if security outweighs everything else (security-heavy weights). We would ship the KB copilot first and add drafting later.
- **Choose C more widely** if the pilot shows that messy free-form emails or corporate actions make up a much larger share than 9%. We would also switch if B escalates more than 25% of covered breaks (SC-4 missed) and golden-set evidence shows an agent clears them safely.
- **Re-cost** if real Pricing Calculator figures move B's cost per break above ₹5 (SC-3).
