"""OpenAI-compatible Chat Completions adapter; requests are injectable in tests."""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Protocol
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class ProviderError(RuntimeError):
    """A call failed or did not return a usable receipt."""


def usd(value) -> Decimal:
    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise ValueError("USD quantities must be finite and nonnegative")
    return amount


@dataclass(frozen=True)
class Price:
    input_per_million: str
    output_per_million: str

    def __post_init__(self):
        usd(self.input_per_million)
        usd(self.output_per_million)

    def cost(self, input_tokens: int, output_tokens: int) -> Decimal:
        return (
            input_tokens * usd(self.input_per_million)
            + output_tokens * usd(self.output_per_million)
        ) / 1_000_000


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int

    def __post_init__(self):
        if not all(type(n) is int and n >= 0 for n in (self.input_tokens, self.output_tokens)):
            raise ValueError("invalid token usage")


class Provider(Protocol):
    def input_bound(self, model: str, prompt: str) -> int: ...
    def complete(self, model: str, prompt: str, max_output_tokens: int) -> Reply: ...


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _post(request: Request, timeout: float) -> dict:
    with build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
        return json.load(response)


@dataclass(frozen=True)
class OpenAICompatible:
    base_url: str
    api_key: str = field(repr=False)
    count_input_upper_bound: Callable[[str, str], int]
    output_limit_field: str = "max_completion_tokens"
    retries: int = 2
    timeout: float = 60.0
    post: Callable[[Request, float], dict] = _post

    def __post_init__(self):
        if self.output_limit_field not in {"max_tokens", "max_completion_tokens"}:
            raise ValueError("unsupported output limit field")
        if not self.base_url.startswith("https://") and self.api_key:
            raise ValueError("authenticated endpoints require HTTPS")
        if self.retries < 0 or self.timeout <= 0:
            raise ValueError("retries must be nonnegative and timeout positive")

    def input_bound(self, model: str, prompt: str) -> int:
        return self.count_input_upper_bound(model, prompt)

    def complete(self, model: str, prompt: str, max_output_tokens: int) -> Reply:
        request = Request(
            self.base_url.rstrip("/") + "/chat/completions",
            data=json.dumps({
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                self.output_limit_field: max_output_tokens,
            }).encode(),
            headers={"Content-Type": "application/json"},
        )
        if self.api_key:
            request.add_header("Authorization", "Bearer " + self.api_key)
        for attempt in range(self.retries + 1):
            try:
                data = self.post(request, self.timeout)
                usage = data["usage"]
                content = data["choices"][0]["message"]["content"]
                if not isinstance(content, str):
                    raise ValueError("expected text content")
                return Reply(content, usage["prompt_tokens"], usage["completion_tokens"])
            except HTTPError as exc:
                status = exc.code
                exc.close()
                if status != 429 or attempt == self.retries:
                    raise ProviderError(f"provider HTTP {status}") from None
                time.sleep(2 ** attempt)
            except (OSError, ValueError, KeyError, TypeError, IndexError):
                raise ProviderError("provider response unavailable or missing text/usage") from None
