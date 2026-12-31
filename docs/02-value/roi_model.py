"""ROI model v1 and success-criteria baseline tables (increments 1.4 / 1.6), from the synthetic pack.

    python3 docs/02-value/roi_model.py        # or: make value-model (runs the cost model first)

Reads data/synthetic/summary.json, docs/02-value/success-criteria-baseline.csv and
docs/03-options/cost-model.json, then rewrites the tables between <!-- value:* --> markers in
docs/02-value/README.md. Every assumption is tagged (A); measured-on-synthetic-data values are (M);
client-stated values are (S).
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
SUMMARY = ROOT / "data" / "synthetic" / "summary.json"
KPIS = HERE / "success-criteria-baseline.csv"
COSTS = ROOT / "docs" / "03-options" / "cost-model.json"
README = HERE / "README.md"

INR_PER_MIN = 12.0  # (S) loaded analyst cost, illustrative
DAYS_PER_YEAR = 250  # (A) Day 3 worked model
BUILD_INR = 12_000_000  # (A) pilot build, placeholder until the team's effort estimate
FALLBACK = 0.10  # (A) low confidence / unknown / no SOP -> handled fully by hand, no saving
REVIEW_MIN = 2.0  # (A) analyst reads the proposal and approves or edits (four-eyes)
# Option B to-be: share of each as-is step the copilot removes (A, to measure in the pilot).
STEP_REDUCTION = {"read_sop": 0.70, "check_records": 0.50, "write_email": 0.50, "log": 0.60}
# How much of that reduction applies per break type (A): judgement-heavy types get half.
ASSIST = {"ssi_mismatch": 1.0, "missing_or_wrong_allocation": 1.0,
          "price_or_quantity_mismatch": 1.0, "unmatched_confirmation": 1.0,
          "insufficient_securities": 0.5, "corporate_action_impact": 0.5}
SENIOR_INR_PER_MIN, SENIOR_MIN_PER_ESCALATION = 20.0, 15.0  # (A)
ESCALATION_TARGET = 0.25  # SC-4
FAIL_COST_INR_PER_WEEK = 300_000  # (A) "a few lakh a week" (I-1), to verify with finance
FAILS_AVOIDED = 1 / 3  # (A) SC-7: open after T+2 from ~6% to <= 4%
TYPE_LABEL = {"ssi_mismatch": "SSI mismatch", "missing_or_wrong_allocation": "Missing / wrong allocation",
              "price_or_quantity_mismatch": "Price or quantity", "unmatched_confirmation": "Unmatched confirmation",
              "insufficient_securities": "Insufficient securities", "corporate_action_impact": "Corporate action"}


def lakh(inr: float) -> str:
    return f"₹{inr / 1e5:,.1f} lakh" if abs(inr) < 1e7 else f"₹{inr / 1e7:,.2f} crore"


def saved_minutes(summary: dict, reduction: float = 1.0) -> tuple[float, dict[str, float]]:
    per_type = {}
    for t, st in summary["breaks"]["by_type"].items():
        steps = st["mean_steps_min"]
        cut = sum(steps[k] * STEP_REDUCTION[k] for k in steps) * ASSIST[t] * reduction
        per_type[t] = cut - REVIEW_MIN
    weighted = sum(summary["breaks"]["by_type"][t]["share"] * m for t, m in per_type.items())
    return weighted * (1 - FALLBACK), per_type


def roi(summary: dict, costs: dict, *, breaks_per_day: float | None = None, reduction: float = 1.0,
        inr_per_min: float = INR_PER_MIN, build: float = BUILD_INR, option: str = "B",
        fallback: float = FALLBACK) -> dict:
    n = breaks_per_day or summary["kpis"]["breaks_total"]
    per_break, _ = saved_minutes(summary, reduction)
    per_break = per_break / (1 - FALLBACK) * (1 - fallback)
    capacity = per_break * n * DAYS_PER_YEAR * inr_per_min
    opt = costs["options"][option]
    run = (opt["tokens_per_break_usd"] * n * DAYS_PER_YEAR + opt["infra_month_usd"] * 12) * costs["inr_per_usd"]
    net = capacity - run
    return {"minutes_saved": per_break, "capacity": capacity, "run": run, "net": net,
            "payback_months": 12 * build / net, "roi_y1": (net - build) / build,
            "hours_per_day": per_break * n / 60}


def baseline_tables(summary: dict, kpis: list[dict]) -> dict[str, list[str]]:
    b, k = summary["breaks"], summary["kpis"]

    def col(name: str) -> list[float]:
        return [float(r[name]) for r in kpis]

    def rng(name: str, d: int = 1) -> str:
        v = col(name)
        return f"{mean(v):,.{d}f} ({min(v):,.{d}f}–{max(v):,.{d}f})"

    rows = [
        "| # | Success criterion | Baseline on synthetic data: 22-day mean (min–max) | Client said (S) | Pilot target | Measured from |",
        "|---|---|---|---|---|---|",
        f"| SC-1 | Break-type accuracy | {rng('manual_tag_accuracy_pct')}% (manual first tag) | n/a | ≥ 90% | `breaks.csv` initial_tag vs break_type |",
        f"| SC-2 | Mean handling time per break | {rng('mean_handling_min')} min | ≈ 22 min | ≤ 14 min | handling_minutes |",
        f"| SC-3 | Cost per break | ₹{k['handling_cost_inr'] / k['breaks_total']:,.0f} analyst time; copilot n/a | ≈ 22 × ₹12 | copilot ≤ ₹5 | minutes × ₹12; [cost model](../03-options/README.md#cost-model) |",
        f"| SC-4 | Escalation rate | {rng('escalated_pct')}% | ≈ 35% | ≤ 25% | escalated |",
        f"| SC-5 | Unapproved writes / sends | {k['four_eyes_breaches_total']:.0f} in 22 days ({b['approval_required_pct']:.0f}% of breaks need approval) | 2–3 per quarter (I-3) | **0** | four_eyes_breaches |",
        f"| SC-6 | SOP citation hit rate | n/a (analysts cite nothing today) | n/a | ≥ 90% | golden set (4.1) |",
        f"| SC-7 | Breaks open after T+2 | {rng('open_after_t2_pct')}% | ≈ 6% | ≤ 4% | open_after_t2 |",
        f"| SC-8 | Account numbers in notes / logs | {rng('account_numbers_in_notes', 0)} per day | n/a | 0 | full_account_in_notes |",
        f"| SC-10 | Second-round counterparty emails | {rng('second_round_email_pct')}% | ≈ 30% (I-2) | ≤ 15% | email_rounds > 1 |",
        f"| n/a | Volume (context) | {rng('breaks_total', 0)} breaks/day | ≈ 1,200, 1,600 peak | n/a | breaks_total |",
    ]
    by_type = ["| Break type | Share | Handling (min) | Read SOP | Check records | Write email | Log | Escalated | Open after T+2 | Needs counterparty message |",
               "|---|---|---|---|---|---|---|---|---|---|"]
    for t, st in b["by_type"].items():
        s = st["mean_steps_min"]
        by_type.append(f"| {TYPE_LABEL[t]} | {st['share']:.0%} | {st['mean_handling_min']} | {s['read_sop']} | "
                       f"{s['check_records']} | {s['write_email']} | {s['log']} | {st['escalated_pct']:.0f}% | "
                       f"{st['open_after_t2_pct']:.0f}% | {st['message_needed_pct']:.0f}% |")
    s = b["mean_steps_min"]
    by_type.append(f"| **All (300 tickets)** | 100% | **{b['mean_handling_min']}** | {s['read_sop']} | {s['check_records']} | "
                   f"{s['write_email']} | {s['log']} | **{b['escalated_pct']:.0f}%** | **{b['open_after_t2_pct']:.1f}%** | "
                   f"{b['message_needed_pct']:.0f}% |")
    return {"baseline": rows, "by-type": by_type}


def roi_tables(summary: dict, costs: dict) -> dict[str, list[str]]:
    base = roi(summary, costs)
    _, per_type = saved_minutes(summary)
    n = summary["kpis"]["breaks_total"]
    esc_saving = (summary["breaks"]["escalated_pct"] / 100 - ESCALATION_TARGET) * n * DAYS_PER_YEAR * \
        SENIOR_MIN_PER_ESCALATION * SENIOR_INR_PER_MIN
    fail_saving = FAIL_COST_INR_PER_WEEK * 52 * FAILS_AVOIDED
    savings = ["| Break type | As-is handling (M) | Minutes removed (A) | Review added (A) | Net saved per break |",
               "|---|---|---|---|---|"]
    for t, m in per_type.items():
        st = summary["breaks"]["by_type"][t]
        savings.append(f"| {TYPE_LABEL[t]} | {st['mean_handling_min']} min | {m + REVIEW_MIN:.1f} min | "
                       f"{REVIEW_MIN:.1f} min | {m:.1f} min |")
    savings.append(f"| **Weighted, after {FALLBACK:.0%} fallback to manual** | **{summary['breaks']['mean_handling_min']} min** "
                   f"| | | **{base['minutes_saved']:.1f} min → {summary['breaks']['mean_handling_min'] - base['minutes_saved']:.1f} min per break** |")
    opt = costs["options"]["B"]
    model = [
        "| Line | Formula | Value |", "|---|---|---|",
        f"| Breaks per day | 22-day synthetic KPI mean (M) | {n:,.0f} |",
        f"| Minutes saved per break | weighted table above (A) | {base['minutes_saved']:.1f} |",
        f"| **Capacity released** | {base['minutes_saved']:.1f} × {n:,.0f} × {DAYS_PER_YEAR} days × ₹{INR_PER_MIN:.0f} | **{lakh(base['capacity'])} / yr** |",
        f"| Run cost, option B | tokens ${opt['tokens_per_break_usd']:.4f}/break × volume + infra ${opt['infra_month_usd']:,.0f}/month × 12, at ₹{costs['inr_per_usd']:.0f} | {lakh(base['run'])} / yr |",
        f"| **Net benefit** | capacity − run cost | **{lakh(base['net'])} / yr** |",
        f"| Build cost | placeholder (A) | {lakh(BUILD_INR)} one-time |",
        f"| **Payback** | build ÷ net × 12 | **{base['payback_months']:.1f} months** |",
        f"| **ROI, year 1** | (net − build) ÷ build | **{base['roi_y1']:.0%}** |",
        f"| Analyst hours released per day | minutes × breaks ÷ 60 | {base['hours_per_day']:,.0f} h (≈ {base['hours_per_day'] / 7.5:,.0f} FTE at 7.5 h) |",
        f"| *Not in the base case:* senior time from fewer escalations | ({summary['breaks']['escalated_pct']:.0f}% → {ESCALATION_TARGET:.0%}) × {SENIOR_MIN_PER_ESCALATION:.0f} min × ₹{SENIOR_INR_PER_MIN:.0f} (A) | +{lakh(esc_saving)} / yr |",
        f"| *Not in the base case:* fails avoided (loss avoided) | ₹{FAIL_COST_INR_PER_WEEK / 1e5:.0f} lakh/week × 52 × ⅓ (A, I-1 'a few lakh a week') | +{lakh(fail_saving)} / yr |",
    ]
    sens = ["| Change (one at a time) | Base | Low case | Net benefit / yr | Payback | ROI yr 1 |", "|---|---|---|---|---|---|"]

    def add(label: str, b: str, low: str, **kw) -> None:
        r = roi(summary, costs, **kw)
        sens.append(f"| {label} | {b} | {low} | {lakh(r['net'])} | {r['payback_months']:.1f} mo | {r['roi_y1']:.0%} |")

    add("Base case", "n/a", "n/a")
    add("Minutes removed per step", "70/50/50/60%", "half of that", reduction=0.5)
    add("Fallback to manual", f"{FALLBACK:.0%}", "40%", fallback=0.40)
    add("Analyst cost per minute", "₹12", "₹10 (Day 3 low case)", inr_per_min=10)
    add("Build cost", "₹1.2 crore", "₹2.0 crore", build=20_000_000)
    add("Run cost: option C instead of B", f"${costs['options']['B']['monthly_usd']:,.0f}/mo",
        f"${costs['options']['C']['monthly_usd']:,.0f}/mo", option="C")
    add("Volume", f"{n:,.0f}/day", "1,000/day", breaks_per_day=1000)
    return {"savings": savings, "roi": model, "roi-sensitivity": sens}


def render(sections: dict[str, list[str]]) -> None:
    text = README.read_text(encoding="utf-8")
    for key, lines in sections.items():
        pattern = re.compile(rf"(<!-- value:{key} -->\n)(?:.*?\n)?(<!-- /value:{key} -->)", re.S)
        if not pattern.search(text):
            raise SystemExit(f"marker value:{key} missing in {README}")
        text = pattern.sub(lambda m, body="\n".join(lines): m.group(1) + body + "\n" + m.group(2), text)
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    summary = json.loads(SUMMARY.read_text())
    costs = json.loads(COSTS.read_text())
    with KPIS.open(encoding="utf-8") as fh:
        kpis = list(csv.DictReader(fh))
    sections = baseline_tables(summary, kpis) | roi_tables(summary, costs)
    if README.exists() and "<!-- value:" in README.read_text(encoding="utf-8"):
        render(sections)
    r = roi(summary, costs)
    print(f"saved {r['minutes_saved']:.1f} min/break, net {lakh(r['net'])}/yr, payback {r['payback_months']:.1f} mo, "
          f"ROI {r['roi_y1']:.0%}")
    for k, v in sections.items():
        print(f"## {k}\n" + "\n".join(v))
