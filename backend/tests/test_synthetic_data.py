"""The synthetic data pack is deterministic, consistent and matches the brief's distributions."""

import csv
import importlib.util
import json
from pathlib import Path

import pytest

from sdc.guardrails.redaction import redact_text

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate_synthetic_data.py"
REPO_DATA = Path(__file__).resolve().parents[2] / "data" / "synthetic"


def _load_script():
    spec = importlib.util.spec_from_file_location("generate_synthetic_data", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def pack(tmp_path_factory):
    gen = _load_script()
    out = tmp_path_factory.mktemp("synthetic")
    summary = gen.generate(out, out / "kpis.csv")
    return gen, out, summary


def test_sizes_match_brief_appendix_b(pack):
    _, out, summary = pack
    assert summary["counts"]["counterparties"] == 150
    assert len(_rows(out / "trades.csv")) == 5000
    assert len(_rows(out / "breaks.csv")) == 300
    assert len(_rows(out / "kpis.csv")) == 22


def test_break_mix_and_baseline_rates(pack):
    gen, _, summary = pack
    b = summary["breaks"]
    for btype, stats in b["by_type"].items():
        assert stats["share"] == pytest.approx(gen.BREAK_TYPES[btype][0], abs=0.005)
    assert b["mean_handling_min"] == pytest.approx(22.0, abs=0.2)
    assert b["escalated_pct"] == pytest.approx(35.0, abs=1.0)
    assert b["open_after_t2_pct"] == pytest.approx(6.0, abs=1.0)
    assert b["manual_tag_accuracy_pct"] == pytest.approx(88.0, abs=1.0)


def test_referential_integrity(pack):
    _, out, _ = pack
    trades = {t["trade_id"]: t for t in _rows(out / "trades.csv")}
    counterparties = {s["counterparty_id"] for s in _rows(out / "ssi.csv")}
    breaks = _rows(out / "breaks.csv")
    assert len({b["trade_id"] for b in breaks}) == len(breaks)  # one break per trade
    for b in breaks:
        trade = trades[b["trade_id"]]
        assert b["counterparty_id"] == trade["counterparty_id"]
        assert b["counterparty_id"] in counterparties
    assert all(t["counterparty_id"] in counterparties for t in trades.values())


def test_account_numbers_only_in_ssi_or_flagged_notes_and_always_redactable(pack):
    _, out, _ = pack
    for s in _rows(out / "ssi.csv"):
        assert s["classification"] == "CONFIDENTIAL"
        assert s["account_number"] not in redact_text(s["account_number"])
    for b in _rows(out / "breaks.csv"):
        row = ",".join(b.values())
        if "ACCT-" in row:
            assert b["full_account_in_notes"] == "True"
        assert "ACCT-" not in redact_text(row)


def test_deterministic(pack, tmp_path):
    gen, out, _ = pack
    gen.generate(tmp_path, tmp_path / "kpis.csv")
    for name in ("ssi.csv", "trades.csv", "breaks.csv", "summary.json"):
        assert (tmp_path / name).read_bytes() == (out / name).read_bytes()


def test_committed_pack_is_up_to_date(pack):
    _, out, _ = pack
    committed = REPO_DATA / "summary.json"
    if not committed.exists():
        pytest.skip("run `make data` to generate data/synthetic")
    assert json.loads(committed.read_text()) == json.loads((out / "summary.json").read_text())
