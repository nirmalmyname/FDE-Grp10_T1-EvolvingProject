"""Build the Sprint 1 executive readout (10 minutes) as PPTX + Markdown from one source.

    uv run --with python-pptx python docs/03-options/readout/build_deck.py

Numbers come from docs/01-discovery, docs/02-value and docs/03-options. Change them there first,
then here, and rebuild. Synthetic data only.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = Path(__file__).parent
SURFACE, INK, INK2, MUTED = "fcfcfb", "0b0b0b", "52514e", "898781"
ACCENT, ACCENT_TINT, RULE, GOOD = "2a78d6", "e4eefa", "dcdbd6", "006300"
FONT = "Calibri"

SLIDES = [
    {
        "title": "Settlement Desk Copilot",
        "subtitle": "Sprint 1 readout to the Head of Settlement Operations\n"
        "Group 10, Team 1: Rahul Joshi (fictional team member), Client Lead · Nirmal Kumar (Platform & DevOps)\nDiscover · frame · value · options  |  Synthetic data only",
        "notes": "0:00-0:30. Presenter: Rahul Joshi (fictional team member), Client Lead. Purpose: agree the problem, the value case and the recommended option, "
        "and get five decisions from you at the end.",
    },
    {
        "title": "The desk is running out of time to fix breaks",
        "tiles": [
            ("Breaks per day", "1,200", "up to 1,600 at month-end"),
            ("Handling time per break", "22 min", "ticket timestamps"),
            ("Escalated", "35%", "to senior or compliance"),
            ("Still open after T+2", "6%", "ageing report"),
        ],
        "bullets": [
            "The shorter settlement cycle roughly halves the time available to fix a break, with no new headcount this year",
            "About half of breaks (SSI 28% + allocation 20% = 48%, M; the ops lead estimates 55%, S) are fixed the same way: check a reference record, then email",
            "Analysts spend their time searching SOPs, swivel-chairing two systems and writing emails, not judging",
            "The headline numbers above are said by the client (S), not yet measured. We verify them against ticket exports in Sprint 2",
        ],
        "notes": "0:30-1:30. Lead with the sponsor's own numbers. Stress they are client-stated (S) and we will "
        "measure them. Quote: 'Analysts would not touch routine breaks.'",
    },
    {
        "title": "What we heard from seven stakeholders",
        "table": [
            ["Stakeholder", "Stance", "What they need to say yes"],
            [
                "Head of Settlement Ops",
                "Champion",
                "Fewer fails and lower cost; will accept approval if it cuts time",
            ],
            [
                "Ops team lead",
                "Cautious",
                "Tool searches and drafts; analysts press send. Not a headcount play",
            ],
            [
                "Compliance officer",
                "Gatekeeper",
                "Four-eyes on every message; reconstruct every decision",
            ],
            [
                "Enterprise architect",
                "Neutral",
                "Approved platforms (Bedrock, AgentCore) and standard patterns",
            ],
            [
                "Information security",
                "Sceptic",
                "No SSI exposure; tested defence against email prompt injection",
            ],
            [
                "Core system owner",
                "Protective",
                "No API: batch file 18:00 in, 20:00 out, like any other feeder",
            ],
            ["Counterparty ops", "External", "One trade, both references, the ask, in five lines"],
        ],
        "col_widths": [3.0, 1.7, 7.6],
        "notes": "1:30-2:30. Seven interviews (Nirmal Kumar, Platform & DevOps). The constraints are not "
        "negotiable: four-eyes, no autonomous writes, data stays in region, batch only.",
    },
    {
        "title": "Not every break needs an agent",
        "table": [
            ["Break type", "Share", "Best fit", "Agent?"],
            ["SSI mismatch", "28%", "Workflow + LLM drafting, human approval", "No"],
            ["Missing / wrong allocation", "20%", "Rule", "No"],
            ["Price or quantity mismatch", "17%", "Rule + LLM explanation", "No"],
            ["Unmatched confirmation", "15%", "RPA / workflow chase", "No"],
            ["Insufficient securities", "11%", "Deterministic alert, human decision", "No"],
            ["Corporate-action impact", "9%", "RAG-heavy agent, bounded, with approval", "Yes"],
        ],
        "col_widths": [3.6, 1.2, 6.0, 1.5],
        "highlight_row": 6,
        "bullets": [
            "'Full automation' answered with evidence: 91% of breaks need a workflow or a rule, not an agent. A human approves every send",
        ],
        "notes": "2:30-3:30. This is the 'when not to use an agent' slide. The sponsor's full-automation wish "
        "becomes: automate the searching and drafting, keep the decision human.",
    },
    {
        "title": "Problem statement",
        "two_col": (
            (
                "In scope (8-week pilot, one desk)",
                [
                    "Triage all six break types with an SOP-cited recommendation",
                    "Read-only trade and SSI lookups",
                    "Drafted messages for the four routine types (80% of volume), sent only after analyst approval",
                    "Approved fixes into the 18:00 IST batch file; full audit trail",
                ],
            ),
            (
                "Out of scope and constraints",
                [
                    "No autonomous sends or writes; no API into Settlement Core",
                    "No funding or borrow decisions (alert only)",
                    "Four-eyes on every outbound message",
                    "Data stays in the approved region; SSI is confidential; no account numbers in logs",
                ],
            ),
        ),
        "notes": "3:30-4:15. Ask the sponsor to confirm the problem statement. Record sign-off in "
        "docs/01-discovery/problem-statement.md.",
    },
    {
        "title": "How we will measure success",
        "table": [
            ["Metric", "Baseline", "Pilot target", "How measured"],
            ["Break-type accuracy", "n/a", "≥ 90%", "Golden set v1 (40 cases), CI gate"],
            [
                "Handling time per break",
                "22 min (S)",
                "≤ 14 min",
                "Ticket timestamps, pilot vs control",
            ],
            ["Copilot cost per break", "n/a", "≤ ₹5", "Tokens × price + infra floor"],
            ["Escalation rate", "35% (S)", "≤ 25%", "Ticket tags"],
            ["Open after T+2", "6% (S)", "≤ 4%", "Ageing report"],
            ["Unapproved writes or sends", "n/a", "0 (hard gate)", "Audit log; eval approval_gate"],
        ],
        "col_widths": [3.4, 2.0, 2.2, 4.7],
        "highlight_row": 6,
        "bullets": [
            "Offline eval today (M, 5 golden cases, offline FakeLLM): break type 5/5, tools 5/5, approval gate 5/5, "
            "SOP citation 4/5. G-005 (stock split) cites the allocation SOP: no corporate-action SOP yet. Fix in Sprint 2 (2.3, 2.5)",
        ],
        "notes": "4:15-5:00. Safety is a hard gate: one unapproved write fails the pilot regardless of "
        "the other numbers. Say the eval gap before anyone asks: one of five cases cites the wrong SOP, "
        "and it is the judgement-heavy corporate-action type.",
    },
    {
        "title": "To-be: the copilot drafts, the analyst decides",
        "flow": [
            "Break raised",
            "Classify + extract",
            "Cited SOP + read-only lookups",
            "Proposal + draft",
            "Analyst approves (four-eyes)",
            "Send / batch file",
            "Audit log",
        ],
        "flow_highlight": 4,
        "bullets": [
            "Low confidence, unknown type or no SOP found → escalate to a human, never guess",
            "Approve, edit or reject: the graph really pauses (LangGraph interrupt) until an analyst acts",
            "Settlement Core gets an approved, validated batch file at 18:00 IST. No API, no autonomous writes",
        ],
        "notes": "5:00-5:45. The approval step is the control compliance asked for. Everything left of it "
        "is assistive; nothing right of it happens without a person.",
    },
    {
        "title": "Value: about 160 analyst-hours a day given back",
        "tiles": [
            ("Net benefit per year (capacity)", "₹2.87 cr", "7.9 min saved × 1,231 breaks/day"),
            ("Payback", "5.0 months", "on ₹1.2 crore build (assumed)"),
            ("ROI, year 1", "139%", "run cost ₹4 lakh/yr"),
        ],
        "table": [
            ["Sensitivity: one change at a time", "Net / yr", "Payback", "ROI yr 1"],
            [
                "Base case (22.0 → 14.1 min per break, 10% manual fallback)",
                "₹2.87 cr",
                "5.0 mo",
                "139%",
            ],
            ["Minutes removed per step halved", "₹1.08 cr", "13.3 mo", "−10%"],
            ["40% of breaks fall back to manual", "₹1.90 cr", "7.6 mo", "58%"],
            ["Build cost ₹2.0 crore", "₹2.87 cr", "8.4 mo", "43%"],
        ],
        "col_widths": [6.5, 1.9, 1.9, 2.0],
        "table_top": 3.55,
        "notes": "5:45-6:45. Measured on the synthetic pack (300 tickets, 22 days of KPIs). Time is capacity, "
        "not cash, until it absorbs growth or replaces overtime. Fewer escalations (+₹92 lakh) and fails avoided "
        "(+₹52 lakh) are not counted. The biggest uncertainty is minutes removed per step: measure it first.",
    },
    {
        "title": "Cost: about ₹1.2 per break, all-in",
        "tiles": [
            ("Copilot cost per break, option B", "₹1.2", "vs ₹267 of analyst time today"),
            ("Monthly run cost, option B", "$392", "27,084 breaks, Mumbai region"),
            ("Largest cost driver (A and B)", "92%", "vector-store floor, not tokens"),
        ],
        "table": [
            ["Option", "Model tokens / break", "Per month", "Main driver"],
            ["A. Knowledge-base copilot", "$0.0011", "$392", "Vector-store floor"],
            ["B. Deterministic workflow", "$0.0006", "$392", "Vector-store floor"],
            ["C. Agent with approval gate", "$0.0526", "$1,795", "Reasoning tokens (> 50%)"],
        ],
        "col_widths": [3.8, 2.6, 1.9, 4.0],
        "highlight_row": 2,
        "table_top": 3.55,
        "bullets": [
            (
                "AWS Pricing Calculator (Mumbai) confirms it: B $398.68/month, C $2,226/month "
                "(no caching entered). C is ≈ ₹5.6 per break, over the ₹5 target unless thinking is off"
            )
        ],
        "notes": "6:45-7:45. Cost is not the constraint; control is. A and B cost the same, but B does much more. "
        "Ask for the pilot budget cap now that the cost model exists.",
    },
    {
        "title": "Recommendation: option B, workflow + approval gate",
        "table": [
            ["Criterion (weight)", "A. KB copilot", "B. Workflow", "C. Agent"],
            ["Fit to success criteria (30%)", "2", "4", "5"],
            ["Cost per break (20%)", "5", "5", "2"],
            ["Feasibility (20%)", "5", "4", "3"],
            ["Adoption (15%)", "4", "4", "3"],
            ["Security / control (15%)", "5", "4", "2"],
            ["Weighted total", "3.95", "4.20", "3.25"],
        ],
        "col_widths": [4.3, 2.6, 2.6, 2.8],
        "highlight_col": 2,
        "bullets": [
            "B leads on base and fit-heavy weights; A leads if cost or security dominate. A is a subset of B, so we ship the KB first",
            "Choose differently: A if drafting outbound is vetoed; C more widely if corporate actions or messy emails exceed ~9% or B escalates > 25%",
        ],
        "notes": "7:45-8:45. Scores were set alone, then agreed; weights were fixed before scoring. Most of the "
        "7.9 minutes saved come from steps A does not touch. Agentic tool choice only in a bounded corporate-action branch.",
    },
    {
        "title": "Risks and controls",
        "table": [
            ["Risk", "Control"],
            [
                "Prompt injection through a counterparty email",
                "Email treated as data; Bedrock Guardrails; red-team set; approval gate",
            ],
            [
                "Wrong SSI written into the batch file",
                "Approval before every write; batch validation and control total",
            ],
            [
                "Account numbers in logs or traces",
                "Masked at the tool boundary; redacting logs; PII guardrail",
            ],
            [
                "Analysts rubber-stamp approvals",
                "Show diffs and citations; sample QA of approved drafts",
            ],
            [
                "Data leaves the approved region",
                "Calculator offered only cross-region routes: confirm in-region models before build",
            ],
            [
                "Baseline numbers are wrong",
                "Verify against ticket exports before the Sprint 4 readout",
            ],
        ],
        "col_widths": [5.0, 7.3],
        "notes": "8:45-9:30. Full register: docs/05-security/risk-register.md (12 risks with owners).",
    },
    {
        "title": "Decisions we need today, and what happens next",
        "two_col": (
            (
                "Decisions from you",
                [
                    "Confirm the problem statement and success criteria",
                    "Set the pilot budget cap (model: $392/month run cost)",
                    "Sponsor a written four-eyes interpretation from compliance",
                    "Introduce us to finance for the cost of a settlement fail",
                    "Back in-region model hosting (no cross-region routes)",
                ],
            ),
            (
                "Sprint 2 (Days 7-11): build",
                [
                    "Structured triage call, 100% valid JSON on 20 breaks",
                    "SOP knowledge base with cited answers",
                    "LangGraph agent with MCP tools, end to end on 10 breaks",
                    "Human approval step demoed to the ops lead and compliance",
                ],
            ),
        ),
        "notes": "9:30-10:00. Close with the three-sentence playback and the asks. Thank the sponsor.",
    },
    {
        "title": "Backup: likely questions from the sponsor",
        "table": [
            ["If they ask", "Answer in one line"],
            [
                "Why not full automation?",
                "91% of breaks need a rule or a workflow; compliance requires four-eyes on every send",
            ],
            [
                "Are these real interview notes?",
                "Synthetic, built from the brief; to be reconciled with the Day 2 role-play notes",
            ],
            [
                "You miss your own 14-minute target",
                "14.1 min is the honest estimate; minutes per step is the first pilot measure",
            ],
            [
                "Why does the calculator differ?",
                "Whole-number rates, no caching entered, Sonnet 5.5: all reconciled in §8",
            ],
            [
                "Does data leave Mumbai?",
                "Not by design; R-07 blocks any cross-region route without approval",
            ],
            [
                "Do you pass your own evals?",
                "Not fully: SOP citation 4/5. The stock-split case cites the wrong SOP; corporate-action SOP due in Sprint 2",
            ],
            [
                "What does it cost to run?",
                "About $400 a month for option B, ≈ ₹1.2 per break vs ₹267 of analyst time",
            ],
        ],
        "col_widths": [4.2, 8.1],
        "notes": "Backup only, outside the 10 minutes. Use when the sponsor or panel raises an objection.",
    },
]


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def text(slide, left, top, width, height, value, size=16, color=INK, bold=False, align=None):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
        run.font.color.rgb = rgb(color)
        if align:
            p.alignment = align
    return box


def bullets(slide, items, top, left=0.6, width=12.1, size=15):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(0.4 * len(items))
    )
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        run = p.add_run()
        run.text = f"•  {item}"
        run.font.size, run.font.name = Pt(size), FONT
        run.font.color.rgb = rgb(INK2)


def tiles(slide, items, top=1.45):
    n = len(items)
    gap, width = 0.25, (12.1 - 0.25 * (n - 1)) / n
    for i, (label, value, sub) in enumerate(items):
        left = 0.6 + i * (width + gap)
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(1.75)
        )
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = rgb("ffffff")
        card.line.color.rgb = rgb(RULE)
        card.shadow.inherit = False
        text(slide, left + 0.2, top + 0.12, width - 0.4, 0.4, label, 13, INK2)
        text(slide, left + 0.2, top + 0.5, width - 0.4, 0.7, value, 32, INK, bold=True)
        text(slide, left + 0.2, top + 1.25, width - 0.4, 0.4, sub, 11, MUTED)


def table(slide, rows, top, widths, highlight_row=None, highlight_col=None):
    height = 0.42 * len(rows)
    widths = [w * 12.1 / sum(widths) for w in widths]
    shape = slide.shapes.add_table(
        len(rows), len(rows[0]), Inches(0.6), Inches(top), Inches(sum(widths)), Inches(height)
    )
    tbl = shape.table
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            hot = (i > 0 and i == highlight_row) or (i > 0 and j == highlight_col)
            cell.fill.fore_color.rgb = rgb(
                ACCENT_TINT if hot else ("f0efec" if i == 0 else "ffffff")
            )
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.text = ""
            run = p.add_run()
            run.text = value
            run.font.size, run.font.name = Pt(13), FONT
            run.font.bold = i == 0 or (hot and j == (highlight_col or 0))
            run.font.color.rgb = rgb(INK if i else INK2)


def flow(slide, steps, highlight, top=1.7):
    n = len(steps)
    gap, width = 0.22, (12.1 - 0.22 * (n - 1)) / n
    for i, step in enumerate(steps):
        left = 0.6 + i * (width + gap)
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(1.2)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = rgb(ACCENT if i == highlight else "ffffff")
        box.line.color.rgb = rgb(ACCENT if i == highlight else RULE)
        box.shadow.inherit = False
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = step
        run.font.size, run.font.name, run.font.bold = Pt(13), FONT, i == highlight
        run.font.color.rgb = rgb("ffffff" if i == highlight else INK)
        if i < n - 1:
            line = slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT,
                Inches(left + width),
                Inches(top + 0.6),
                Inches(left + width + gap),
                Inches(top + 0.6),
            )
            line.line.color.rgb = rgb(MUTED)
            line.line.width = Pt(1.5)


def build_pptx(path: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for n, s in enumerate(SLIDES, 1):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(SURFACE)
        if n == 1:
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, 0, Inches(3.2), Inches(0.25), Inches(1.6)
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = rgb(ACCENT)
            bar.line.fill.background()
            text(slide, 0.6, 2.9, 12, 1, s["title"], 44, INK, bold=True)
            text(slide, 0.6, 3.95, 12, 1.2, s["subtitle"], 18, INK2)
        else:
            text(slide, 0.6, 0.45, 12.1, 0.8, s["title"], 28, INK, bold=True)
            rule = slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT, Inches(0.6), Inches(1.2), Inches(12.7), Inches(1.2)
            )
            rule.line.color.rgb = rgb(RULE)
            text(
                slide, 11.7, 7.0, 1.0, 0.3, f"{n} / {len(SLIDES)}", 10, MUTED, align=PP_ALIGN.RIGHT
            )
            text(
                slide,
                0.6,
                7.0,
                8,
                0.3,
                "Settlement Desk Copilot · Sprint 1 · synthetic data",
                10,
                MUTED,
            )
        y = 1.45
        if "tiles" in s:
            tiles(slide, s["tiles"])
            y = 3.45
        if "flow" in s:
            flow(slide, s["flow"], s["flow_highlight"])
            y = 3.3
        if "table" in s:
            top = s.get("table_top", y)
            table(
                slide,
                s["table"],
                top,
                s["col_widths"],
                s.get("highlight_row"),
                s.get("highlight_col"),
            )
            y = top + 0.42 * len(s["table"]) + 0.3
        if "two_col" in s:
            for k, (head, items) in enumerate(s["two_col"]):
                left = 0.6 + k * 6.25
                text(slide, left, 1.5, 5.85, 0.5, head, 18, ACCENT if k == 0 else INK, bold=True)
                bullets(slide, items, 2.1, left=left, width=5.85, size=16)
        if "bullets" in s:
            bullets(slide, s["bullets"], y)
        slide.notes_slide.notes_text_frame.text = s["notes"]
    prs.save(path)


def build_markdown(path: Path) -> None:
    out = [
        "# Sprint 1 executive readout (10 minutes)",
        "",
        (
            "Source for `sprint1-executive-readout.pptx`; regenerate with "
            "`uv run --with python-pptx python docs/03-options/readout/build_deck.py`. Synthetic data only."
        ),
        "",
    ]
    for n, s in enumerate(SLIDES, 1):
        out += [f"## {n}. {s['title']}", ""]
        if "subtitle" in s:
            out += [s["subtitle"].replace("\n", "  \n"), ""]
        if "tiles" in s:
            out += [
                "| " + " | ".join(t[0] for t in s["tiles"]) + " |",
                "|" + "---|" * len(s["tiles"]),
                "| " + " | ".join(f"**{t[1]}** ({t[2]})" for t in s["tiles"]) + " |",
                "",
            ]
        if "flow" in s:
            out += [
                " → ".join(
                    f"**{x}**" if i == s["flow_highlight"] else x for i, x in enumerate(s["flow"])
                ),
                "",
            ]
        if "table" in s:
            rows = s["table"]
            out += ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
            out += ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]
        if "two_col" in s:
            for head, items in s["two_col"]:
                out += [f"**{head}**", ""] + [f"- {i}" for i in items] + [""]
        if "bullets" in s:
            out += [f"- {b}" for b in s["bullets"]] + [""]
        out += [f"> Speaker notes: {s['notes']}", ""]
    path.write_text("\n".join(out))


if __name__ == "__main__":
    build_pptx(OUT / "sprint1-executive-readout.pptx")
    build_markdown(OUT / "sprint1-executive-readout.md")
    print("wrote", OUT / "sprint1-executive-readout.pptx")
