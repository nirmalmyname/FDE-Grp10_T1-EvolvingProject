"""Cost model for options A / B / C, driven by the synthetic data pack (increment 1.7).

    python3 docs/03-options/cost_model.py        # or: make cost-model

Reads data/synthetic/summary.json (volumes, message sizes, break mix) and writes:
  - the tables between <!-- cost-model:* --> markers in docs/03-options/README.md
  - docs/03-options/cost-model.json (monthly cost per option, read by docs/02-value/roi_model.py)

Prices: AWS Price List API, on-demand, in-region Asia Pacific (Mumbai) ap-south-1, pulled 2026-12-31
(service codes AmazonBedrock, AmazonBedrockFoundationModels, AmazonBedrockAgentCore, AmazonES,
AWSLambda). Step Functions had no ap-south-1 rows in the API, so its price is assumed (A).
Token counts: words x 1.33 or characters / 4; every non-measured number is tagged (A).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUMMARY = ROOT / "data" / "synthetic" / "summary.json"
README = Path(__file__).with_name("README.md")
OUT_JSON = Path(__file__).with_name("cost-model.json")
INR_PER_USD = 85.0  # (A)
DAYS_PER_MONTH = 22  # working days (S, brief baseline)
HOURS_PER_MONTH = 730

# US$ per 1M tokens: input, output (reasoning is billed as output), cache write, cache read.
MODELS = {
    "Nova Lite": (0.071, 0.284, 0.0, 0.01775),
    "Nova Pro": (0.94, 3.76, 0.0, 0.235),
    "Claude Haiku 5.5": (0.11, 0.55, 0.1375, 0.011),
    "Claude Sonnet 5.6": (2.20, 11.00, 2.75, 0.11),
}
PRICE_SOURCES = {
    "Nova Lite": "APS3-NovaLite-input/output-tokens, -cache-read-input-token-count",
    "Nova Pro": "APS3-NovaPro-input/output-tokens, -cache-read-input-token-count",
    "Claude Haiku 5.5": "APS3_input/output/cache_write/cache_read_tokens_standard (in-region)",
    "Claude Sonnet 5.6": "APS3_input/output/cache_write/cache_read_tokens_standard (in-region)",
}
EMBED_PER_M = 0.024  # Titan Text Embeddings V2, APS3-TitanEmbeddingV2-Text-input-tokens
AOSS_OCU_HOUR = 0.2472  # OpenSearch Serverless indexing / search OCU, APS3-IndexingOCU / SearchOCU
LAMBDA_REQ, LAMBDA_GB_S = 0.20 / 1e6, 0.0000166667  # APS3-Request, APS3-Lambda-GB-Second
SFN_TRANSITION = 0.025 / 1000  # (A) standard workflow; no ap-south-1 rows in the API
AGENTCORE_VCPU_H, AGENTCORE_GB_H = 0.0895, 0.00945  # APS3-Runtime:Consumption-based:vCPU / Memory
GATEWAY_CALL = 0.000005  # APS3-Gateway:Consumption-based:API-Invocations
MEMORY_INGEST_GB = 1.0  # APS3-Memory:Consumption-based:STM-Ingest

CACHE_HIT = 0.95  # (A) ~2.3 breaks/min over the day keeps a 5-minute cache warm; 5% writes
SOP_CHUNK_TOKENS = 400  # (A) the brief's SOPs are 40+ pages; today's repo SOPs are tiny
EVAL_CASES = 300 + 40  # synthetic tickets + golden set v1 (4.1)


@dataclass
class Step:
    name: str
    model: str
    share: float  # fraction of breaks that run this step
    calls: float  # calls per break when the step runs (retries, questions, regenerations)
    prefix: int  # cacheable prefix tokens (system prompt, few-shot, tool schemas)
    variable: int  # uncached input tokens per call
    output: int  # visible output tokens per call
    reasoning: int = 0  # thinking tokens per call (billed as output)
    note: str = ""

    def per_call(self) -> dict[str, float]:
        cached = self.prefix > 0 and MODELS[self.model][3] > 0
        return {
            "input": self.variable + (0 if cached else self.prefix),
            "cache_write": self.prefix * (1 - CACHE_HIT) if cached else 0,
            "cache_read": self.prefix * CACHE_HIT if cached else 0,
            "output": self.output,
            "reasoning": self.reasoning,
        }

    def cost_per_break(self, cache: bool = True) -> float:
        p_in, p_out, p_w, p_r = MODELS[self.model]
        t = self.per_call()
        if not cache:
            t = {**t, "input": t["input"] + t["cache_write"] + t["cache_read"], "cache_write": 0,
                 "cache_read": 0}
        usd = (t["input"] * p_in + t["cache_write"] * p_w + t["cache_read"] * p_r
               + (t["output"] + t["reasoning"]) * p_out) / 1e6
        return usd * self.calls * self.share


def inputs(s: dict) -> dict:
    b = s["breaks"]
    tok = {
        "break_record": round(b["description_words_mean"] * 1.33 + 70),  # (M) text + ~70 for fields
        "trade_record": round(s["trades"]["csv_row_chars_mean"] * 1.8 / 4),  # (M) JSON ~1.8x CSV
        "ssi_record": round(s["ssi"]["csv_row_chars_mean"] * 1.8 / 4),  # (M) masked account
        "inbound_message": round(b["inbound_message_words_mean"] * 1.33),  # (M)
        "inbound_share": b["inbound_message_pct"] / 100,  # (M)
        "message_share": b["message_needed_pct"] / 100,  # (M)
        "breaks_per_day": s["kpis"]["breaks_total"],  # (M) synthetic 22-day KPIs
    }
    tok["breaks_per_month"] = round(tok["breaks_per_day"] * DAYS_PER_MONTH)
    by_type = b["by_type"]
    # SSI is looked up for SSI mismatch and unmatched confirmation (nodes/lookup.py rule).
    tok["ssi_share"] = by_type["ssi_mismatch"]["share"] + by_type["unmatched_confirmation"]["share"]
    return tok


def option_a(t: dict) -> list[Step]:
    q = 3 * 0.80  # (A, Day 4) 3 questions on 80% of breaks
    return [Step("Analyst question -> cited answer (RetrieveAndGenerate)", "Claude Haiku 5.5", 1.0, q,
                 prefix=1100, variable=45 + 350 + 5 * SOP_CHUNK_TOKENS, output=300,
                 note="prefix: system + citation rules; variable: question 45, chat history 350, 5 chunks")]


def option_b(t: dict) -> list[Step]:
    lookups = t["trade_record"] + t["ssi_record"] * t["ssi_share"]
    return [
        Step("Classify (structured JSON triage)", "Nova Lite", 1.0, 1.02, prefix=1200,
             variable=t["break_record"], output=90, note="2% retried on invalid JSON (2.1)"),
        Step("Extract fields from counterparty message", "Nova Lite", t["inbound_share"], 1.0,
             prefix=800, variable=t["inbound_message"] + 30, output=150,
             note="only breaks with an inbound message"),
        Step("Propose resolution with cited SOP", "Claude Haiku 5.5", 1.0, 1.0, prefix=1500,
             variable=round(t["break_record"] + 90 + 150 * t["inbound_share"] + lookups
                            + 3 * SOP_CHUNK_TOKENS), output=350,
             note="break + triage + extracted fields + trade/SSI + 3 SOP chunks"),
        Step("Draft counterparty message", "Claude Haiku 5.5", t["message_share"], 1.15,
             prefix=1200, variable=350 + t["break_record"] + t["trade_record"], output=220,
             note="I-7 five-line style rubric in prefix; 15% regenerated after analyst edit"),
    ]


TOOLS_BY_TYPE = {  # tool results added to the agent's context, in order (A, from nodes/lookup.py)
    "ssi_mismatch": ["trade", "ssi", "sop"],
    "missing_or_wrong_allocation": ["trade", "sop"],
    "price_or_quantity_mismatch": ["trade", "sop"],
    "unmatched_confirmation": ["trade", "ssi", "sop"],
    "insufficient_securities": ["trade", "position", "sop"],
    "corporate_action_impact": ["trade", "ca_notice", "sop", "sop"],
}
REASONING_PER_TURN = 700  # (A) extended-thinking budget 2,000, typical use ~700
AGENT_PREFIX = 2600  # (A) system 1,200 + 5 tool schemas x 200 + policy rules 400


def option_c_agent(t: dict, s: dict, model: str = "Claude Sonnet 5.6",
                   reasoning: int = REASONING_PER_TURN, cache: bool = True) -> dict:
    """Simulate the tool loop per break type with incremental prompt caching."""
    sizes = {"trade": t["trade_record"], "ssi": t["ssi_record"], "position": 60,
             "ca_notice": 900, "sop": 3 * SOP_CHUNK_TOKENS}
    p_in, p_out, p_w, p_r = MODELS[model]
    totals = {"turns": 0.0, "input": 0.0, "cache_write": 0.0, "cache_read": 0.0, "output": 0.0,
              "reasoning": 0.0, "usd": 0.0, "tool_calls": 0.0}
    for btype, stats in s["breaks"]["by_type"].items():
        w = stats["share"]
        tools = TOOLS_BY_TYPE[btype] + (["replan"] if btype == "corporate_action_impact" else [])
        context = t["break_record"] + t["inbound_message"] * t["inbound_share"]
        new = context  # uncached content entering this turn
        turns = len(tools) + 1  # one turn per tool call + final propose/draft turn
        for i in range(turns):
            final = i == turns - 1
            out = (350 + 220 * t["message_share"]) if final else 120  # final: proposal + draft
            cached_prefix_read = AGENT_PREFIX * CACHE_HIT
            cached_prefix_write = AGENT_PREFIX * (1 - CACHE_HIT)
            conv_read = (context - new) if cache else 0  # conversation cached by previous turn
            uncached = new if cache else context
            if not cache:
                uncached += AGENT_PREFIX
                cached_prefix_read = cached_prefix_write = 0
            conv_write = new if cache else 0  # cache the new tail for the next turn
            usd = (uncached * 0 + (cached_prefix_write + conv_write) * p_w
                   + (cached_prefix_read + conv_read) * p_r + (out + reasoning) * p_out) / 1e6
            if not cache:
                usd = (uncached * p_in + (out + reasoning) * p_out) / 1e6
            for k, v in (("turns", 1), ("input", uncached if not cache else 0),
                         ("cache_write", cached_prefix_write + conv_write),
                         ("cache_read", cached_prefix_read + conv_read), ("output", out),
                         ("reasoning", reasoning), ("usd", usd),
                         ("tool_calls", 0 if final else 1)):
                totals[k] += w * v
            if not final:
                tool = tools[i]
                added = sizes.get(tool, 150) + 120 + reasoning  # result + prior call + thinking
                context += added
                new = added
    return totals


def option_c(t: dict, s: dict) -> tuple[list[Step], dict]:
    agent = option_c_agent(t, s)
    return [Step("Extract fields from counterparty message", "Nova Lite", t["inbound_share"], 1.0,
                 prefix=800, variable=t["inbound_message"] + 30, output=150,
                 note="pre-processing outside the agent loop")], agent


def infra(option: str, t: dict, agent: dict | None = None) -> dict[str, float]:
    n = t["breaks_per_month"]
    lines = {"OpenSearch Serverless KB (2 OCU, redundancy on)": 2 * AOSS_OCU_HOUR * HOURS_PER_MONTH}
    queries = {"A": 2.4, "B": 1.0, "C": 1.3}[option]
    lines["Titan V2 query embeddings"] = n * queries * 45 * EMBED_PER_M / 1e6
    if option == "B":
        lines["Step Functions (14 transitions/break) (A)"] = n * 14 * SFN_TRANSITION
        lines["Lambda (6 calls x 3 s x 512 MB)"] = n * 6 * (LAMBDA_REQ + 3 * 0.5 * LAMBDA_GB_S)
    if option == "A":
        lines["Lambda (API for the chat UI, 2.4 calls x 4 s x 512 MB)"] = n * 2.4 * (
            LAMBDA_REQ + 4 * 0.5 * LAMBDA_GB_S)
    if option == "C" and agent:
        session_s, active_cpu_s = agent["turns"] * 8, agent["turns"] * 1.5  # (A)
        lines["AgentCore Runtime (1 vCPU active, 2 GB for session)"] = n * (
            active_cpu_s / 3600 * AGENTCORE_VCPU_H + session_s / 3600 * 2 * AGENTCORE_GB_H)
        lines["AgentCore Gateway tool calls"] = n * agent["tool_calls"] * GATEWAY_CALL
        lines["AgentCore Memory (≈ 30 KB short-term events/break)"] = n * 30e3 / 1e9 * MEMORY_INGEST_GB
    return lines


def fmt(x: float, d: int = 0) -> str:
    return f"{x:,.{d}f}"


def money(x: float) -> str:
    return f"${x:,.0f}" if x >= 100 else (f"${x:,.2f}" if x >= 1 else f"${x:,.4f}")


def step_table(steps: list[Step], t: dict) -> list[str]:
    rows = ["| Step | Model | Share of breaks | Calls | Input (uncached) | Cache write | Cache read "
            "| Output | Reasoning | US$ per break |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for st in steps:
        c = st.per_call()
        rows.append(f"| {st.name} | {st.model} | {st.share:.0%} | {st.calls:g} | {fmt(c['input'])} | "
                    f"{fmt(c['cache_write'])} | {fmt(c['cache_read'])} | {fmt(c['output'])} | "
                    f"{fmt(c['reasoning'])} | {st.cost_per_break():.5f} |")
    return rows


def build() -> tuple[dict, dict[str, list[str]]]:
    s = json.loads(SUMMARY.read_text())
    t = inputs(s)
    n = t["breaks_per_month"]
    a, b = option_a(t), option_b(t)
    c_steps, agent = option_c(t, s)
    tok = {"A": sum(x.cost_per_break() for x in a), "B": sum(x.cost_per_break() for x in b),
           "C": sum(x.cost_per_break() for x in c_steps) + agent["usd"]}
    infra_lines = {"A": infra("A", t), "B": infra("B", t), "C": infra("C", t, agent)}
    result = {}
    for o in "ABC":
        fixed = sum(infra_lines[o].values())
        monthly = tok[o] * n + fixed
        result[o] = {"tokens_per_break_usd": tok[o], "tokens_month_usd": tok[o] * n,
                     "infra_month_usd": fixed, "monthly_usd": monthly, "per_break_usd": monthly / n,
                     "per_break_inr": monthly / n * INR_PER_USD,
                     "eval_run_usd": tok[o] * EVAL_CASES}
    sections: dict[str, list[str]] = {}
    sections["inputs"] = [
        "| Input | Value | Source |", "|---|---|---|",
        f"| Breaks per day | {fmt(t['breaks_per_day'], 0)} (peak 1,599 at month-end) | (M) 22-day synthetic KPIs |",
        f"| Breaks per month | {fmt(n)} | (M) × 22 working days |",
        f"| Break record | {t['break_record']} tokens | (M) description 12.1 words + fields |",
        f"| Trade record (JSON) | {t['trade_record']} tokens | (M) trades.csv row size |",
        f"| SSI record (JSON, masked) | {t['ssi_record']} tokens | (M) ssi.csv row size |",
        f"| Inbound counterparty message | {t['inbound_message']} tokens on {t['inbound_share']:.0%} of breaks"
        f" (p95 ≈ {round(s['breaks']['inbound_message_words_p95'] * 1.33)}) | (M) breaks.csv |",
        f"| Breaks needing a counterparty message | {t['message_share']:.0%} | (M) breaks.csv |",
        f"| Breaks needing an SSI lookup | {t['ssi_share']:.0%} | (M) SSI + unmatched share |",
        f"| SOP chunk | {SOP_CHUNK_TOKENS} tokens (k = 3, or 5 for option A) | (A) |",
        f"| Prompt-cache hit rate | {CACHE_HIT:.0%} of prefix tokens read, {1 - CACHE_HIT:.0%} written | (A) |",
        f"| Exchange rate | ₹{INR_PER_USD:.0f} / US$ | (A) |",
    ]
    sections["prices"] = ["| Model | Input | Output (incl. reasoning) | Cache write | Cache read | Price-list usage type |",
                          "|---|---|---|---|---|---|"] + [
        f"| {m} | ${p[0]} | ${p[1]} | {'free' if p[2] == 0 else '$' + str(p[2])} | ${p[3]} | {PRICE_SOURCES[m]} |"
        for m, p in MODELS.items()]
    sections["option-a"] = step_table(a, t)
    sections["option-b"] = step_table(b, t)
    sections["option-c"] = step_table(c_steps, t) + [
        f"| Agent loop: classify, choose tools, propose, draft ({agent['turns']:.2f} turns avg) | "
        f"Claude Sonnet 5.6 | 100% | {agent['turns']:.2f} | {fmt(agent['input'])} | {fmt(agent['cache_write'])} "
        f"| {fmt(agent['cache_read'])} | {fmt(agent['output'])} | {fmt(agent['reasoning'])} | "
        f"{agent['usd']:.5f} |"]
    for o in "ABC":
        sections[f"infra-{o.lower()}"] = ["| Line | US$ per month |", "|---|---|"] + [
            f"| {k} | {money(v)} |" for k, v in infra_lines[o].items()]
    names = {"A": "A. Knowledge-base copilot", "B": "B. Deterministic workflow",
             "C": "C. Agent with approval gate"}
    sections["summary"] = ["| Option | Model tokens / break | Model tokens / month | Infra / month | **Total / month** "
                           "| **All-in per break** | One eval run (340 cases) |", "|---|---|---|---|---|---|---|"] + [
        f"| {names[o]} | ${r['tokens_per_break_usd']:.4f} | {money(r['tokens_month_usd'])} | "
        f"{money(r['infra_month_usd'])} | **{money(r['monthly_usd'])}** | "
        f"**${r['per_break_usd']:.3f} ≈ ₹{r['per_break_inr']:.2f}** | {money(r['eval_run_usd'])} |"
        for o, r in result.items()]
    sens = []

    def row(label: str, option: str, monthly: float) -> None:
        base = result[option]["monthly_usd"]
        sens.append(f"| {option} | {label} | {'+' if monthly >= base else '−'}{money(abs(monthly - base))} "
                    f"| {money(monthly)} |")

    fixed = {o: sum(infra_lines[o].values()) for o in "ABC"}
    row("No prompt caching", "A", sum(x.cost_per_break(cache=False) for x in a) * n + fixed["A"])
    row("Twice as many questions (6 per break)", "A", 2 * tok["A"] * n + fixed["A"])
    row("No prompt caching", "B", sum(x.cost_per_break(cache=False) for x in b) * n + fixed["B"])
    b_sonnet = [Step(**{**x.__dict__, "model": "Claude Sonnet 5.6"}) if x.model.startswith("Claude") else x
                for x in b]
    row("Propose + draft on Claude Sonnet 5.6", "B", sum(x.cost_per_break() for x in b_sonnet) * n + fixed["B"])
    b_nova = [Step(**{**x.__dict__, "model": "Nova Pro"}) if x.model.startswith("Claude") else x for x in b]
    row("Propose + draft on Nova Pro", "B", sum(x.cost_per_break() for x in b_nova) * n + fixed["B"])
    row("Dev/test vector store (1 OCU, no redundancy)", "B", result["B"]["monthly_usd"] - AOSS_OCU_HOUR * HOURS_PER_MONTH)
    row("Month-end peak every day (1,599/day)", "B", tok["B"] * 1599 * DAYS_PER_MONTH + fixed["B"])
    c_extract = sum(x.cost_per_break() for x in c_steps)
    for label, kw in (("No prompt caching", {"cache": False}), ("Reasoning budget doubled (1,400/turn)",
                      {"reasoning": 2 * REASONING_PER_TURN}), ("No extended thinking", {"reasoning": 0}),
                      ("Agent on Claude Haiku 5.5", {"model": "Claude Haiku 5.5"})):
        ag = option_c_agent(t, s, **kw)
        row(label, "C", (c_extract + ag["usd"]) * n + fixed["C"] - infra_lines["C"]["AgentCore Runtime (1 vCPU active, 2 GB for session)"]
            + infra("C", t, ag)["AgentCore Runtime (1 vCPU active, 2 GB for session)"])
    sections["sensitivity"] = ["| Option | Change (one at a time) | Effect / month | New total |",
                               "|---|---|---|---|"] + sens
    calc = ["| Estimate | Service line | Monthly quantity | Expected US$ / month | Link |",
            "|---|---|---|---|---|"]

    def model_lines(label: str, steps: list[Step], extra: dict | None = None) -> None:
        per_model: dict[str, dict[str, float]] = {}
        for st in steps:
            q = per_model.setdefault(st.model, dict.fromkeys(
                ("input", "cache_write", "cache_read", "output", "reasoning", "usd"), 0.0))
            for k, v in st.per_call().items():
                q[k] += v * st.calls * st.share * n
            q["usd"] += st.cost_per_break() * n
        if extra:
            q = per_model.setdefault("Claude Sonnet 5.6", dict.fromkeys(
                ("input", "cache_write", "cache_read", "output", "reasoning", "usd"), 0.0))
            for k in ("input", "cache_write", "cache_read", "output", "reasoning"):
                q[k] += extra[k] * n
            q["usd"] += extra["usd"] * n
        first = True
        for m, q in per_model.items():
            qty = ", ".join(f"{k.replace('_', ' ')} {q[k] / 1e6:,.1f} M" for k in (
                "input", "cache_write", "cache_read", "output", "reasoning") if q[k] > 0)
            calc.append(f"| {label if first else ''} | Bedrock {m} (on-demand) | {qty} tokens | "
                        f"{money(q['usd'])} | {'_paste after saving_' if first else ''} |")
            first = False

    model_lines("**Option B**", b)
    for k, v in infra_lines["B"].items():
        calc.append(f"| | {k} | see infra table | {money(v)} | |")
    calc.append(f"| | **Total B** | | **{money(result['B']['monthly_usd'])}** | |")
    model_lines("**Option C**", c_steps, agent)
    for k, v in infra_lines["C"].items():
        calc.append(f"| | {k} | see infra table | {money(v)} | |")
    calc.append(f"| | **Total C** | | **{money(result['C']['monthly_usd'])}** | |")
    sections["calculator"] = calc
    payload = {"source": "docs/03-options/cost_model.py", "breaks_per_month": n,
               "inr_per_usd": INR_PER_USD, "options": result}
    return payload, sections


def render(sections: dict[str, list[str]]) -> None:
    text = README.read_text(encoding="utf-8")
    for key, lines in sections.items():
        pattern = re.compile(rf"(<!-- cost-model:{key} -->\n)(?:.*?\n)?(<!-- /cost-model:{key} -->)", re.S)
        if not pattern.search(text):
            raise SystemExit(f"marker cost-model:{key} missing in {README}")
        text = pattern.sub(lambda m, body="\n".join(lines): m.group(1) + body + "\n" + m.group(2), text)
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    payload, sections = build()
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if README.exists() and "<!-- cost-model:" in README.read_text(encoding="utf-8"):
        render(sections)
    for o, r in payload["options"].items():
        print(f"{o}: ${r['monthly_usd']:,.0f}/month, ${r['per_break_usd']:.4f} per break "
              f"(tokens ${r['tokens_month_usd']:,.0f}, infra ${r['infra_month_usd']:,.0f})")
