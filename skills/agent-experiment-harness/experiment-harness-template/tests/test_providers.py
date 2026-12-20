import json
from decimal import Decimal
from urllib.error import HTTPError

import pytest

from experiment_harness.providers import OpenAICompatible, Price, ProviderError


def test_openai_compatible_request_transient_throttle_and_metering(monkeypatch):
    monkeypatch.setattr("experiment_harness.providers.time.sleep", lambda _: None)
    attempts = []

    def post(request, timeout):
        attempts.append((request, timeout))
        if len(attempts) == 1:
            raise HTTPError(request.full_url, 429, "rate limited", {}, None)
        return {
            "choices": [{"message": {"content": "answer"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 4},
        }

    client = OpenAICompatible("https://provider.example/v1/", "fake", lambda model, prompt: 12,
                              output_limit_field="max_tokens", post=post)
    assert client.input_bound("model", "prompt") == 12
    reply = client.complete("model", "prompt", 7)
    request, timeout = attempts[1]
    assert len(attempts) == 2
    assert timeout == 60.0
    assert request.full_url == "https://provider.example/v1/chat/completions"
    assert request.get_header("Authorization") == "Bearer fake"
    assert json.loads(request.data) == {
        "model": "model", "max_tokens": 7, "messages": [{"role": "user", "content": "prompt"}],
    }
    assert reply.text == "answer"
    assert Price("2", "4").cost(reply.input_tokens, reply.output_tokens) == Decimal("0.000036")


def test_missing_usage_is_not_retried():
    calls = []

    def post(request, timeout):
        calls.append(request)
        return {"choices": [{"message": {"content": "answer"}}]}

    client = OpenAICompatible("https://provider.example/v1", "", lambda model, prompt: 1, post=post)
    with pytest.raises(ProviderError, match="missing text/usage"):
        client.complete("model", "prompt", 2)
    assert len(calls) == 1
