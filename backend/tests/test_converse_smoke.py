"""Offline test for scripts/converse_smoke.py - Bedrock is stubbed, no AWS needed."""

import importlib.util
from pathlib import Path

import pytest

from sdc.llm.client import LLMResponse

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "converse_smoke.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("converse_smoke", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _StubClient:
    def __init__(self, model_id: str, region: str, max_tokens: int = 1024) -> None:
        self.model_id, self.region = model_id, region

    def converse(self, system: str, user: str) -> LLMResponse:
        return LLMResponse("A trade break is a mismatch between records.", 12, 9)


def test_prints_answer_and_token_usage(monkeypatch, capsys):
    smoke = _load_script()
    monkeypatch.setattr(smoke, "BedrockConverseClient", _StubClient)

    assert smoke.main(["--model-id", "test-model", "--region", "us-east-1"]) == 0

    out = capsys.readouterr().out
    assert "test-model (us-east-1)" in out
    assert "tokens:  in=12 out=9" in out
    assert "mismatch between records" in out


def test_requires_a_model_id(monkeypatch):
    smoke = _load_script()
    monkeypatch.setattr(smoke, "BedrockConverseClient", _StubClient)
    monkeypatch.setattr(smoke.get_settings(), "bedrock_model_id", "")

    with pytest.raises(SystemExit):
        smoke.main([])
