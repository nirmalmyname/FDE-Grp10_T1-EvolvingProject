"""Generate the SDC synthetic data pack (brief Appendix B) - deterministic, stdlib only.

    cd backend && uv run python scripts/generate_synthetic_data.py          # or: make data

Writes, relative to the repo root:
  data/synthetic/ssi.csv        150 counterparties' standing settlement instructions (CONFIDENTIAL)
  data/synthetic/trades.csv     5,000 captured (booked) trades
  data/synthetic/breaks.csv     300 historical break tickets with handling times and outcomes
  data/synthetic/summary.json   measured statistics used by docs/02-value and docs/03-options
  docs/02-value/success-criteria-baseline.csv   22 working days of desk KPIs (baseline)

Distributions follow the brief and the discovery notes (docs/01-discovery/README.md):
break mix 28/20/17/15/11/9 %, ~22 min mean handling, ~35 % escalated, ~6 % open after T+2,
~55 % SSI + allocation, ~30 % of counterparty emails needing a second round, 18:00 IST core cut-off.
Everything is invented. Account numbers use the ACCT-######## format that
sdc.guardrails.redaction masks.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
from statistics import mean

SEED = 20261231
REPO = Path(__file__).resolve().parents[2]
IST = "+05:30"

N_COUNTERPARTIES, N_TRADES, N_BREAKS = 150, 5000, 300
TARGET_MEAN_MIN = 22.0
TRADE_START, TRADE_END = date(2026, 10, 1), date(2026, 12, 24)
KPI_START, KPI_DAYS = date(2026, 11, 3), 22

# break_type: (share, mean handling min, P(escalate), P(open after T+2), P(cp message), sop)
BREAK_TYPES: dict[str, tuple[float, float, float, float, float, str]] = {
    "ssi_mismatch": (0.28, 20.0, 0.25, 0.04, 0.95, "SOP-001"),
    "missing_or_wrong_allocation": (0.20, 16.0, 0.15, 0.03, 0.35, "SOP-002"),
    "price_or_quantity_mismatch": (0.17, 21.0, 0.35, 0.05, 0.90, "SOP-003"),
    "unmatched_confirmation": (0.15, 18.0, 0.30, 0.06, 1.00, "SOP-004"),
    "insufficient_securities": (0.11, 30.0, 0.70, 0.14, 0.40, "SOP-006"),
    "corporate_action_impact": (0.09, 38.0, 0.75, 0.12, 0.70, "SOP-005"),
}
# Share of hands-on minutes per step (I-2: ~8 / 7 / 5 / 2 of 22 min).
STEP_SPLIT = {"read_sop": 0.36, "check_records": 0.32, "write_email": 0.23, "log": 0.09}

MARKETS = {  # country: (currency, equity place of settlement, equity cycle days, weight)
    "IN": ("INR", "NSDL", 1, 0.45),
    "US": ("USD", "DTC", 1, 0.20),
    "GB": ("GBP", "CREST", 2, 0.15),
    "SG": ("SGD", "CDP", 2, 0.10),
    "HK": ("HKD", "CCASS", 2, 0.05),
    "DE": ("EUR", "Clearstream", 2, 0.05),
}
CUSTODIANS = [
    "Custodian One (synthetic)",
    "Harbour Trust Custody (synthetic)",
    "Meridian Securities Services (synthetic)",
    "Northgate Custody (synthetic)",
    "Silverline Depository Services (synthetic)",
    "Tidewater Global Custody (synthetic)",
    "Banyan Custodial Services (synthetic)",
    "Keystone Settlement Bank (synthetic)",
]
NAME_A = [
    "Aster",
    "Birch",
    "Cobalt",
    "Delta",
    "Ember",
    "Falcon",
    "Granite",
    "Harbor",
    "Indigo",
    "Juniper",
    "Kestrel",
    "Lumen",
    "Maple",
    "Nimbus",
    "Onyx",
    "Pinnacle",
    "Quartz",
    "Riverside",
    "Summit",
    "Tamarind",
]
NAME_B = [
    "Capital",
    "Securities",
    "Markets",
    "Asset Management",
    "Investments",
    "Bank",
    "Partners",
    "Advisors",
]
CP_TYPES = [("broker_dealer", 0.40), ("bank", 0.25), ("asset_manager", 0.25), ("custodian", 0.10)]
DETECTED_BY = {
    "ssi_mismatch": ["matching_engine", "counterparty_email", "custody_report"],
    "missing_or_wrong_allocation": ["matching_engine", "ops_dashboard"],
    "price_or_quantity_mismatch": [
        "confirmation_platform",
        "matching_engine",
        "counterparty_email",
    ],
    "unmatched_confirmation": ["confirmation_platform", "ops_dashboard"],
    "insufficient_securities": ["custody_report", "ops_dashboard"],
    "corporate_action_impact": ["corporate_action_notice", "custody_report", "counterparty_email"],
}
RESOLUTIONS = {
    "ssi_mismatch": [
        (
            "SSI_UPDATED_OUR_SIDE",
            "Our SSI was stale; updated after call-back to known number and re-instructed.",
        ),
        ("SSI_CP_CORRECTED", "Counterparty confirmed our SSI; they corrected their instruction."),
        (
            "SSI_CUSTODIAN_CHANGE",
            "Counterparty changed custodian; new SSI verified by call-back, batch line approved.",
        ),
    ],
    "missing_or_wrong_allocation": [
        ("ALLOC_REBOOKED", "Block re-allocated across fund accounts per the allocation file."),
        ("ALLOC_CP_RESENT", "Counterparty re-sent allocation; matched on second attempt."),
    ],
    "price_or_quantity_mismatch": [
        ("PRICE_AMENDED_OUR_SIDE", "Booking error; trade amended to the confirmed price."),
        ("PRICE_CP_CORRECTED", "Counterparty corrected the confirmation price."),
        ("QTY_AMENDED", "Quantity amended after trader confirmation."),
    ],
    "unmatched_confirmation": [
        ("CP_AFFIRMED", "Counterparty affirmed after chaser."),
        ("CP_AFFIRMED_LATE", "Affirmed after the 14:00 IST escalation."),
    ],
    "insufficient_securities": [
        ("STOCK_BORROWED", "Funding desk arranged a borrow; trade settled."),
        ("PARTIAL_SETTLED", "Partial delivery settled; residual rolled to next cycle."),
        ("TRADE_FAILED", "Could not source stock; trade failed and was reported."),
    ],
    "corporate_action_impact": [
        ("CA_ENTITLEMENT_ADJUSTED", "Entitlement recomputed for the dividend; claim raised."),
        ("CA_QTY_ADJUSTED_SPLIT", "Quantity adjusted for the stock split; re-instructed."),
        ("CA_CLAIM_RAISED", "Market claim raised with the counterparty."),
    ],
}


def _weighted(rng: random.Random, items: list[tuple[str, float]]) -> str:
    return rng.choices([k for k, _ in items], weights=[w for _, w in items])[0]


def _lognormal(rng: random.Random, mean_value: float, sigma: float = 0.45) -> float:
    return rng.lognormvariate(math.log(mean_value) - sigma**2 / 2, sigma)


def _business_days(start: date, end: date) -> list[date]:
    days, d = [], start
    while d <= end:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


def _add_business_days(d: date, n: int) -> date:
    while n:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def _ts(d: date, minutes_after_8: float) -> str:
    return (datetime.combine(d, time(8, 0)) + timedelta(minutes=minutes_after_8)).strftime(
        "%Y-%m-%dT%H:%M:%S"
    ) + IST


def _account(rng: random.Random) -> str:
    return f"ACCT-{rng.randint(10_000_000, 99_999_999)}"


def _bic(rng: random.Random, country: str) -> str:
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    return "SYN" + rng.choice(letters) + country + "".join(rng.choices(letters, k=2)) + "XXX"


def _mask(account: str) -> str:
    return "****" + account[-4:]


def make_ssi(rng: random.Random) -> tuple[list[dict], list[dict]]:
    countries = [(c, v[3]) for c, v in MARKETS.items()]
    counterparties, rows, used = [], [], set()
    for i in range(1, N_COUNTERPARTIES + 1):
        while True:
            name = f"{rng.choice(NAME_A)} {rng.choice(NAME_B)}"
            if name not in used:
                used.add(name)
                break
        country = _weighted(rng, countries)
        cp = {
            "counterparty_id": f"CP-{i:03d}",
            "counterparty_name": f"{name} (synthetic)",
            "counterparty_type": _weighted(rng, CP_TYPES),
            "country": country,
        }
        counterparties.append(cp)
        currencies = [MARKETS[country][0]] + (
            ["USD"] if country != "US" and rng.random() < 0.6 else []
        )
        for ccy in currencies:
            for scope in ["equity", "bond"] if rng.random() < 0.35 else ["all"]:
                changed = rng.random() < 0.12  # recent custodian / account change: SSI-break risk
                place = next((m[1] for m in MARKETS.values() if m[0] == ccy), "Euroclear")
                if scope == "bond":
                    place = (
                        "Euroclear"
                        if ccy not in ("INR", "USD")
                        else ("NSDL" if ccy == "INR" else "Fedwire")
                    )
                verified = TRADE_END - timedelta(days=rng.randint(5, 400))
                rows.append(
                    {
                        "ssi_id": f"SSI-{len(rows) + 1:04d}",
                        **cp,
                        "currency": ccy,
                        "asset_class_scope": scope,
                        "custodian": rng.choice(CUSTODIANS),
                        "custodian_bic": _bic(rng, country),
                        "account_number": _account(rng),
                        "place_of_settlement": place,
                        "effective_from": (
                            verified - timedelta(days=rng.randint(30, 900))
                        ).isoformat(),
                        "last_verified": verified.isoformat(),
                        "changed_last_30d": changed,
                        "status": "active",
                        "classification": "CONFIDENTIAL",
                    }
                )
    return counterparties, rows


def make_instruments(rng: random.Random) -> list[dict]:
    instruments = []
    for i in range(1, 141):
        asset = "equity" if i <= 80 else ("bond" if i <= 115 else "etf")
        country = _weighted(rng, [(c, v[3]) for c, v in MARKETS.items()])
        ccy = MARKETS[country][0]
        prefix = {"IN": "INE", "US": "US0", "GB": "GB0", "SG": "SG1", "HK": "HK0", "DE": "DE0"}[
            country
        ]
        isin = f"{prefix}{rng.randint(100_000, 999_999)}{rng.randint(10, 99)}{rng.randint(0, 9)}"[
            :12
        ]
        kind = {
            "equity": "Ord Shs",
            "bond": f"{rng.choice([5.25, 6.1, 7.18, 4.5, 3.75])}% {2028 + i % 8} Bond",
            "etf": "Index ETF",
        }[asset]
        base = {"INR": 1800, "USD": 140, "GBP": 9, "SGD": 12, "HKD": 75, "EUR": 85}[ccy]
        instruments.append(
            {
                "isin": isin,
                "name": f"{rng.choice(NAME_A)} {kind} (synthetic)",
                "asset_class": asset,
                "country": country,
                "currency": ccy,
                "ref_price": round(rng.uniform(95, 105), 3)
                if asset == "bond"
                else round(base * rng.uniform(0.2, 2.5), 2),
            }
        )
    return instruments


def make_trades(
    rng: random.Random, counterparties: list[dict], instruments: list[dict]
) -> list[dict]:
    days = _business_days(TRADE_START, TRADE_END)
    cp_weights = [
        1 / (r + 5) for r in range(len(counterparties))
    ]  # long tail: top names dominate flow
    asset_weights = [("equity", 0.55), ("bond", 0.30), ("etf", 0.15)]
    by_asset = {a: [x for x in instruments if x["asset_class"] == a] for a, _ in asset_weights}
    trades = []
    for i in range(N_TRADES):
        asset = _weighted(rng, asset_weights)
        ins = rng.choice(by_asset[asset])
        cp = rng.choices(counterparties, weights=cp_weights)[0]
        td = rng.choice(days)
        cycle = (
            1
            if asset == "bond" and ins["currency"] in ("USD", "INR")
            else (2 if asset == "bond" else MARKETS[ins["country"]][2])
        )
        if asset == "bond":
            qty = rng.randint(1, 100) * 100_000
            price = round(ins["ref_price"] * rng.uniform(0.995, 1.005), 3)
            notional = qty * price / 100
        else:
            qty = max(10, int(round(_lognormal(rng, 6000, 1.0), -1)))
            price = round(ins["ref_price"] * rng.uniform(0.97, 1.03), 2)
            notional = qty * price
        is_block = asset != "bond" and rng.random() < 0.18
        trades.append(
            {
                "trade_id": f"TRD-{200_001 + i}",
                "counterparty_id": cp["counterparty_id"],
                "instrument_isin": ins["isin"],
                "instrument_name": ins["name"],
                "asset_class": asset,
                "side": rng.choice(["buy", "sell"]),
                "quantity": qty,
                "price": price,
                "currency": ins["currency"],
                "notional": round(notional, 2),
                "trade_date": td.isoformat(),
                "settlement_date": _add_business_days(td, cycle).isoformat(),
                "settlement_cycle": f"T+{cycle}",
                "is_block": is_block,
                "allocation_accounts": rng.randint(2, 8) if is_block else 1,
                "book": {"equity": "EQ-CASH", "bond": "FI-RATES", "etf": "EQ-ETF"}[asset],
                "trader_id": f"TR-{rng.randint(1, 25):02d}",
                "booked_at": _ts(td, rng.uniform(75, 480)),
                "status": "settled",
            }
        )
    return trades


def _break_detail(
    rng: random.Random, btype: str, trade: dict, ssi_rows: list[dict]
) -> tuple[str, str, str, str]:
    """Return (field_in_dispute, our_value, counterparty_value, description).

    Account numbers are masked.
    """
    cp, ccy = trade["counterparty_id"], trade["currency"]
    if btype == "ssi_mismatch":
        ssi = next(
            (s for s in ssi_rows if s["counterparty_id"] == cp and s["currency"] == ccy), None
        ) or next(s for s in ssi_rows if s["counterparty_id"] == cp)
        field = rng.choice(["account_number", "custodian", "custodian_bic", "place_of_settlement"])
        ours = {
            "account_number": _mask(ssi["account_number"]),
            "custodian": ssi["custodian"],
            "custodian_bic": ssi["custodian_bic"],
            "place_of_settlement": ssi["place_of_settlement"],
        }[field]
        theirs = {
            "account_number": _mask(_account(rng)),
            "custodian": rng.choice(CUSTODIANS),
            "custodian_bic": _bic(rng, "XX"),
            "place_of_settlement": rng.choice(["Euroclear", "DTC", "NSDL"]),
        }[field]
        return (
            field,
            ours,
            theirs,
            (
                f"Counterparty SSI shows a different {field.replace('_', ' ')} than our record "
                f"for this {ccy} {trade['asset_class']} trade."
            ),
        )
    if btype == "missing_or_wrong_allocation":
        n = trade["allocation_accounts"] if trade["is_block"] else rng.randint(2, 6)
        got = rng.choice([0, max(1, n - 1), n + 1])
        return (
            "allocation",
            f"{n} accounts",
            f"{got} accounts",
            f"Block trade of {int(trade['quantity']):,} received with {got} of {n} "
            "fund allocations.",
        )
    if btype == "price_or_quantity_mismatch":
        if rng.random() < 0.6:
            delta = rng.choice([-1, 1]) * rng.choice([0.01, 0.05, 0.27, 0.5, 1.0])
            theirs = round(trade["price"] + delta, 3)
            return (
                "price",
                str(trade["price"]),
                str(theirs),
                f"Confirmation price {theirs} does not match booked price {trade['price']}.",
            )
        theirs = int(trade["quantity"] * rng.choice([0.5, 0.9, 1.1, 10]))
        return (
            "quantity",
            str(int(trade["quantity"])),
            str(theirs),
            f"Confirmation quantity {theirs:,} does not match booked quantity "
            f"{int(trade['quantity']):,}.",
        )
    if btype == "unmatched_confirmation":
        return (
            "affirmation",
            "confirmation sent",
            "not affirmed",
            "Counterparty has not affirmed the confirmation; "
            "affirmation is late for settlement date.",
        )
    if btype == "insufficient_securities":
        short = int(trade["quantity"] * rng.uniform(0.05, 1.0))
        return (
            "available_position",
            f"{int(trade['quantity']):,} required",
            f"{int(trade['quantity']) - short:,} available",
            f"Seller is short {short:,} units for delivery on settlement date.",
        )
    event = rng.choice(["cash dividend", "2-for-1 stock split", "bonus issue", "merger"])
    return (
        "entitlement",
        "pre-event quantity",
        f"post-{event} entitlement",
        f"A {event} with record date before settlement changes entitlement on this pending trade.",
    )


def make_breaks(rng: random.Random, trades: list[dict], ssi_rows: list[dict]) -> list[dict]:
    counts = {t: round(v[0] * N_BREAKS) for t, v in BREAK_TYPES.items()}
    types = [t for t, n in counts.items() for _ in range(n)]
    rng.shuffle(types)
    eligible = {
        "missing_or_wrong_allocation": [t for t in trades if t["is_block"]],
        "corporate_action_impact": [t for t in trades if t["asset_class"] != "bond"],
    }
    # Exact per-type quotas (not coin flips) so headline rates match the client-stated baseline.
    quota: dict[str, dict[str, set[int]]] = {}
    for t, (_, _, p_esc, p_open, p_msg, _) in BREAK_TYPES.items():
        idx = [i for i, x in enumerate(types) if x == t]
        quota[t] = {
            "escalated": set(rng.sample(idx, round(p_esc * len(idx)))),
            "open_t2": set(rng.sample(idx, round(p_open * len(idx)))),
            "msg": set(rng.sample(idx, round(p_msg * len(idx)))),
        }
    mistag = set(
        rng.sample(range(len(types)), round(0.12 * len(types)))
    )  # manual tagging ~88% right
    leak = set(rng.sample(range(len(types)), round(0.01 * len(types))))  # full account in notes ~1%
    used: set[str] = set()
    breaks = []
    for i, btype in enumerate(types, 1):
        q = quota[btype]
        _, mean_min, _, _, _, sop = BREAK_TYPES[btype]
        pool = eligible.get(btype, trades)
        trade = rng.choice(pool)
        while trade["trade_id"] in used:
            trade = rng.choice(pool)
        used.add(trade["trade_id"])
        trade_date = date.fromisoformat(trade["trade_date"])
        field, ours, theirs, description = _break_detail(rng, btype, trade, ssi_rows)

        handling = max(4.0, _lognormal(rng, mean_min))
        msg_needed = (i - 1) in q["msg"]
        split = dict(STEP_SPLIT)
        if not msg_needed:  # internal note only: email time goes to records checks
            split["check_records"] += split["write_email"] - 0.05
            split["write_email"] = 0.05
        steps = {k: round(handling * v, 1) for k, v in split.items()}
        escalated = (i - 1) in q["escalated"]
        open_t2 = (i - 1) in q["open_t2"]
        inbound_words = 0
        detected_by = rng.choice(DETECTED_BY[btype])
        if detected_by == "counterparty_email" or (msg_needed and rng.random() < 0.5):
            inbound_words = int(_lognormal(rng, 220, 0.8))  # forwarded chains create a long tail
        second = rng.random() < 0.30  # I-2: ~30% of emails need a second round
        email_rounds = (1 + second + (second and rng.random() < 0.25)) if msg_needed else 0
        raised_min = rng.uniform(0, 600)  # 08:00-18:00 IST
        resolved_min = (
            raised_min
            + handling
            + (rng.uniform(60, 360) * email_rounds if msg_needed else rng.uniform(10, 90))
        )
        resolve_day = _add_business_days(trade_date, 3) if open_t2 else trade_date
        code, note = rng.choice(RESOLUTIONS[btype])
        if open_t2 and btype == "insufficient_securities":
            code, note = RESOLUTIONS[btype][2]
        failed = code == "TRADE_FAILED" or (open_t2 and rng.random() < 0.6)
        full_account_in_notes = (
            i - 1
        ) in leak  # baseline for SC-8 (manual notes leak account numbers)
        if full_account_in_notes:
            acct = next(
                s["account_number"]
                for s in ssi_rows
                if s["counterparty_id"] == trade["counterparty_id"]
            )
            note += f" Analyst note: confirmed account {acct} with counterparty."
        approval = msg_needed or btype in (
            "ssi_mismatch",
            "missing_or_wrong_allocation",
            "price_or_quantity_mismatch",
        )
        initial_tag = (
            rng.choice([t for t in BREAK_TYPES if t != btype]) if (i - 1) in mistag else btype
        )
        notional = trade["notional"]
        severity = (
            "high"
            if notional > 5e7 or open_t2
            else ("medium" if notional > 5e6 or escalated else "low")
        )
        breaks.append(
            {
                "break_id": f"BRK-H{i:04d}",
                "trade_id": trade["trade_id"],
                "counterparty_id": trade["counterparty_id"],
                "break_type": btype,
                "initial_tag": initial_tag,
                "severity": severity,
                "detected_by": detected_by,
                "field_in_dispute": field,
                "our_value": ours,
                "counterparty_value": theirs,
                "description": description,
                "raised_at": _ts(trade_date, raised_min),
                "inbound_message_words": inbound_words,
                "has_forwarded_chain": inbound_words > 0 and rng.random() < 0.4,
                "counterparty_message_needed": msg_needed,
                "email_rounds": email_rounds,
                "minutes_read_sop": steps["read_sop"],
                "minutes_check_records": steps["check_records"],
                "minutes_write_email": steps["write_email"],
                "minutes_log": steps["log"],
                "handling_minutes": round(sum(steps.values()), 1),
                "counterparty_wait_minutes": round(resolved_min - raised_min - handling)
                if msg_needed
                else 0,
                "escalated": escalated,
                "escalated_to": (
                    ("compliance" if rng.random() < 0.25 else "senior_analyst")
                    if btype not in ("insufficient_securities",)
                    else "funding_desk"
                )
                if escalated
                else "",
                "sop_ref": sop,
                "resolution_code": code,
                "resolution_note": note,
                "status": "failed" if failed else "resolved",
                "resolved_at": _ts(resolve_day, min(resolved_min, 840)),
                "open_after_t2": open_t2,
                "settlement_failed": failed,
                "approval_required": approval,
                "four_eyes_breach": False,  # ~2-3 a quarter (I-3): see daily KPIs
                "full_account_in_notes": full_account_in_notes,
                "analyst_id": f"AN-{rng.randint(1, 60):02d}",
                "approver_id": f"AN-{rng.randint(1, 60):02d}" if approval else "",
            }
        )
    # Calibrate hands-on minutes to the client-stated 22-minute mean (I-1), keeping type shape.
    factor = TARGET_MEAN_MIN / mean(b["handling_minutes"] for b in breaks)
    for b in breaks:
        for k in STEP_SPLIT:
            b[f"minutes_{k}"] = round(b[f"minutes_{k}"] * factor, 1)
        b["handling_minutes"] = round(sum(b[f"minutes_{k}"] for k in STEP_SPLIT), 1)
    for t in trades:
        if t["trade_id"] in used:
            b = next(b for b in breaks if b["trade_id"] == t["trade_id"])
            t["status"] = "failed" if b["settlement_failed"] else "settled_after_break"
    return breaks


def make_daily_kpis(rng: random.Random, breaks: list[dict]) -> list[dict]:
    """22 working days of desk KPIs, resampled from the tickets (success-criteria baseline)."""
    rows = []
    for d in _business_days(KPI_START, KPI_START + timedelta(days=40))[:KPI_DAYS]:
        month_end = d.day >= 27 or d.day <= 2
        n = round(rng.gauss(1520 if month_end else 1150, 40 if month_end else 60))
        sample = rng.choices(breaks, k=400)
        mins = mean(b["handling_minutes"] for b in sample) * (1.08 if month_end else 1.0)
        msg = [b for b in sample if b["counterparty_message_needed"]]
        rows.append(
            {
                "date": d.isoformat(),
                "month_end": month_end,
                "breaks_total": n,
                "mean_handling_min": round(mins, 1),
                "escalated_pct": round(100 * mean(b["escalated"] for b in sample), 1),
                "open_after_t2_pct": round(100 * mean(b["open_after_t2"] for b in sample), 1),
                "settlement_fails": round(n * mean(b["settlement_failed"] for b in sample)),
                "manual_tag_accuracy_pct": round(
                    100 * mean(b["initial_tag"] == b["break_type"] for b in sample), 1
                ),
                "second_round_email_pct": round(100 * mean(b["email_rounds"] > 1 for b in msg), 1),
                "four_eyes_breaches": int(rng.random() < 0.04),
                "account_numbers_in_notes": round(
                    n * mean(b["full_account_in_notes"] for b in sample)
                ),
                "analyst_hours": round(n * mins / 60),
                "handling_cost_inr": round(n * mins * 12),
            }
        )
    return rows


def summarise(ssi: list[dict], trades: list[dict], breaks: list[dict], kpis: list[dict]) -> dict:
    def words(text: str) -> int:
        return len(text.split())

    by_type = {}
    for t in BREAK_TYPES:
        bs = [b for b in breaks if b["break_type"] == t]
        by_type[t] = {
            "count": len(bs),
            "share": round(len(bs) / len(breaks), 3),
            "mean_handling_min": round(mean(b["handling_minutes"] for b in bs), 1),
            "mean_steps_min": {
                k: round(mean(b[f"minutes_{k}"] for b in bs), 1) for k in STEP_SPLIT
            },
            "escalated_pct": round(100 * mean(b["escalated"] for b in bs), 1),
            "open_after_t2_pct": round(100 * mean(b["open_after_t2"] for b in bs), 1),
            "message_needed_pct": round(
                100 * mean(b["counterparty_message_needed"] for b in bs), 1
            ),
            "mean_wait_min": round(
                mean(b["counterparty_wait_minutes"] for b in bs if b["counterparty_message_needed"])
                if any(b["counterparty_message_needed"] for b in bs)
                else 0
            ),
        }
    msg = [b for b in breaks if b["counterparty_message_needed"]]
    inbound = [b["inbound_message_words"] for b in breaks if b["inbound_message_words"]]
    return {
        "seed": SEED,
        "counts": {
            "counterparties": len({s["counterparty_id"] for s in ssi}),
            "ssi_rows": len(ssi),
            "trades": len(trades),
            "breaks": len(breaks),
            "kpi_days": len(kpis),
        },
        "breaks": {
            "mean_handling_min": round(mean(b["handling_minutes"] for b in breaks), 1),
            "mean_steps_min": {
                k: round(mean(b[f"minutes_{k}"] for b in breaks), 1) for k in STEP_SPLIT
            },
            "escalated_pct": round(100 * mean(b["escalated"] for b in breaks), 1),
            "open_after_t2_pct": round(100 * mean(b["open_after_t2"] for b in breaks), 1),
            "settlement_failed_pct": round(100 * mean(b["settlement_failed"] for b in breaks), 1),
            "manual_tag_accuracy_pct": round(
                100 * mean(b["initial_tag"] == b["break_type"] for b in breaks), 1
            ),
            "message_needed_pct": round(100 * len(msg) / len(breaks), 1),
            "second_round_email_pct": round(100 * mean(b["email_rounds"] > 1 for b in msg), 1),
            "mean_counterparty_wait_min": round(mean(b["counterparty_wait_minutes"] for b in msg)),
            "inbound_message_pct": round(100 * len(inbound) / len(breaks), 1),
            "inbound_message_words_mean": round(mean(inbound)),
            "inbound_message_words_p95": sorted(inbound)[int(0.95 * len(inbound))],
            "description_words_mean": round(mean(words(b["description"]) for b in breaks), 1),
            "approval_required_pct": round(100 * mean(b["approval_required"] for b in breaks), 1),
            "four_eyes_breaches": sum(b["four_eyes_breach"] for b in breaks),
            "full_account_in_notes": sum(b["full_account_in_notes"] for b in breaks),
            "by_type": by_type,
        },
        "trades": {
            "asset_mix_pct": {
                a: round(100 * n / len(trades), 1)
                for a, n in Counter(t["asset_class"] for t in trades).items()
            },
            "block_pct": round(100 * mean(t["is_block"] for t in trades), 1),
            "csv_row_chars_mean": round(
                mean(len(",".join(str(v) for v in t.values())) for t in trades)
            ),
        },
        "ssi": {
            "changed_last_30d_pct": round(100 * mean(s["changed_last_30d"] for s in ssi), 1),
            "csv_row_chars_mean": round(
                mean(len(",".join(str(v) for v in s.values())) for s in ssi)
            ),
        },
        "kpis": {
            k: round(mean(r[k] for r in kpis), 1)
            for k in (
                "breaks_total",
                "mean_handling_min",
                "escalated_pct",
                "open_after_t2_pct",
                "settlement_fails",
                "manual_tag_accuracy_pct",
                "second_round_email_pct",
                "analyst_hours",
                "handling_cost_inr",
            )
        }
        | {
            "four_eyes_breaches_total": sum(r["four_eyes_breaches"] for r in kpis),
            "account_numbers_in_notes_total": sum(r["account_numbers_in_notes"] for r in kpis),
        },
    }


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def generate(out_dir: Path, kpi_path: Path, seed: int = SEED) -> dict:
    rng = random.Random(seed)
    counterparties, ssi = make_ssi(rng)
    trades = make_trades(rng, counterparties, make_instruments(rng))
    breaks = make_breaks(rng, trades, ssi)
    kpis = make_daily_kpis(rng, breaks)
    summary = summarise(ssi, trades, breaks, kpis)
    _write_csv(out_dir / "ssi.csv", ssi)
    _write_csv(out_dir / "trades.csv", trades)
    _write_csv(out_dir / "breaks.csv", breaks)
    _write_csv(kpi_path, kpis)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO / "data" / "synthetic")
    parser.add_argument(
        "--kpi", type=Path, default=REPO / "docs" / "02-value" / "success-criteria-baseline.csv"
    )
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args(argv)
    s = generate(args.out, args.kpi, args.seed)
    b = s["breaks"]
    print(f"wrote {s['counts']} to {args.out}")
    print(
        f"breaks: mean {b['mean_handling_min']} min, escalated {b['escalated_pct']}%, "
        f"open after T+2 {b['open_after_t2_pct']}%, "
        f"manual tag accuracy {b['manual_tag_accuracy_pct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
