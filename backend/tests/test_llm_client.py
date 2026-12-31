"""BedrockConverseClient request shape - boto3 is stubbed, no AWS needed."""

import sys
import types

from sdc.llm.client import BedrockConverseClient


class _FakeRuntime:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {"message": {"content": [{"text": "ok"}]}},
            "usage": {"inputTokens": 7, "outputTokens": 2},
        }


def _client(monkeypatch, **kwargs) -> tuple[BedrockConverseClient, _FakeRuntime]:
    runtime = _FakeRuntime()
    fake_boto3 = types.SimpleNamespace(client=lambda *_a, **_k: runtime)
    monkeypatch.setitem(sys.modules, "boto3", fake_boto3)
    return BedrockConverseClient("in.anthropic.claude-haiku-5-5", "ap-south-1", **kwargs), runtime


def test_omits_temperature_by_default(monkeypatch):
    # Claude Haiku 5.5 rejects `temperature` ("deprecated for this model"), found by `make smoke`.
    client, runtime = _client(monkeypatch)

    resp = client.converse("system", "user")

    assert runtime.calls[0]["inferenceConfig"] == {"maxTokens": 1024}
    assert (resp.text, resp.input_tokens, resp.output_tokens) == ("ok", 7, 2)


def test_sends_temperature_when_set(monkeypatch):
    client, runtime = _client(monkeypatch, temperature=0.0)

    client.converse("system", "user")

    assert runtime.calls[0]["inferenceConfig"] == {"maxTokens": 1024, "temperature": 0.0}
