"""Run serial paired blocks with a caller-enforced spending envelope."""

import json
import os
import random
import time
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import fcntl

from .providers import Price, Provider, ProviderError, usd


class AllowanceExceeded(RuntimeError):
    """The next call would exceed the trial allowance."""


@dataclass(frozen=True)
class Allowance:
    max_calls: int
    max_input_tokens_per_call: int
    max_output_tokens_per_call: int
    max_cost_usd: str

    def __post_init__(self):
        caps = (self.max_calls, self.max_input_tokens_per_call, self.max_output_tokens_per_call)
        if not all(type(n) is int and n > 0 for n in caps):
            raise ValueError("call and token caps must be positive integers")
        usd(self.max_cost_usd)


@dataclass(frozen=True)
class Block:
    id: str
    task: str
    seed: int


@dataclass(frozen=True)
class Arm:
    name: str
    provider: Provider
    model: str
    price: Price
    solve: Callable[[Block, "Trial"], str]


class Trial:
    def __init__(self, arm: Arm, allowance: Allowance):
        self._arm = arm
        self.allowance = allowance
        self.calls = self.input_tokens = self.output_tokens = 0
        self.cost = Decimal(0)
        self._failed = False

    def complete(self, prompt: str) -> str:
        if self._failed:
            raise ProviderError("trial has an unverified receipt")
        cap = self.allowance
        if self.calls >= cap.max_calls:
            raise AllowanceExceeded("call cap")
        bound = self._arm.provider.input_bound(self._arm.model, prompt)
        if type(bound) is not int or not 0 <= bound <= cap.max_input_tokens_per_call:
            raise AllowanceExceeded("input cap or invalid input bound")
        worst = self._arm.price.cost(bound, cap.max_output_tokens_per_call)
        if self.cost + worst > usd(cap.max_cost_usd):
            raise AllowanceExceeded("cost cap")
        self._failed = True
        reply = self._arm.provider.complete(self._arm.model, prompt, cap.max_output_tokens_per_call)
        if reply.input_tokens > bound or reply.output_tokens > cap.max_output_tokens_per_call:
            raise ProviderError("receipt exceeds reserved token bound; reconcile before resuming")
        self.calls += 1
        self.input_tokens += reply.input_tokens
        self.output_tokens += reply.output_tokens
        self.cost += self._arm.price.cost(reply.input_tokens, reply.output_tokens)
        self._failed = False
        return reply.text


@dataclass(frozen=True)
class RunResult:
    stop: str
    added: int
    spent_usd: Decimal
    projected_block_usd: Decimal = Decimal(0)


def _append(stream, event):
    stream.write(json.dumps(event, allow_nan=False) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def _load(stream):
    stream.seek(0)
    return [json.loads(line) for line in stream]


def _state(events):
    rows, spent, pending = {}, Decimal(0), None
    for event in events:
        key = (event["block"], event["arm"])
        kind = event["kind"]
        if kind == "start" and pending is None and key not in rows:
            pending = key
        elif kind in {"trial", "reconcile"} and key == pending:
            spent += usd(event["cost_usd"])
            if kind == "trial":
                rows[key] = event
            pending = None
        else:
            raise ValueError(f"invalid or duplicate checkpoint event: {kind} {key}")
    return rows, spent, pending


def _manifest(blocks, arms, allowance, seed, revision):
    design = {
        "blocks": [asdict(block) for block in blocks],
        "arms": [(arm.name, arm.model, asdict(arm.price)) for arm in arms],
        "allowance": asdict(allowance),
        "seed": seed,
        "revision": revision,
    }
    fingerprint = sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()
    return {
        "kind": "manifest", "schema": 1, "sha256": fingerprint,
        "blocks": [block.id for block in blocks], "arms": [arm.name for arm in arms],
    }


def run(
    checkpoint: Path,
    blocks: Iterable[Block],
    arms: Iterable[Arm],
    score: Callable[[Block, str], bool],
    allowance: Allowance,
    *,
    total_budget_usd: str,
    seed: int,
    revision: str,
) -> RunResult:
    """Run only missing trials, preserving order and equal allowance on resume."""
    blocks, arms = tuple(blocks), tuple(arms)
    if not blocks or len({b.id for b in blocks}) != len(blocks):
        raise ValueError("provide blocks with unique IDs")
    if len(arms) < 2 or len({a.name for a in arms}) != len(arms):
        raise ValueError("provide at least two uniquely named arms")
    if not revision:
        raise ValueError("provide a revision identifying arm, provider and scorer settings")
    budget, trial_cap = usd(total_budget_usd), usd(allowance.max_cost_usd)
    manifest = _manifest(blocks, arms, allowance, seed, revision)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    added = 0
    with checkpoint.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        events = _load(stream)
        if events and events[0] != manifest:
            raise ValueError("checkpoint manifest mismatch; use a new checkpoint for a changed design")
        if not events:
            _append(stream, manifest)
        rows, spent, pending = _state(events[1:])
        if pending is not None:
            raise RuntimeError(f"unreconciled trial {pending}; verify billing before resuming")
        for block in blocks:
            order = list(arms)
            random.Random(json.dumps([seed, block.id])).shuffle(order)
            todo = [arm for arm in order if (block.id, arm.name) not in rows]
            if not todo:
                continue
            projected = trial_cap * len(todo)
            if spent + projected > budget:
                return RunResult("projected_block_cap", added, spent, projected)
            for arm in todo:
                key = {"block": block.id, "arm": arm.name}
                _append(stream, {"kind": "start", **key})
                trial = Trial(arm, allowance)
                start = time.perf_counter()
                try:
                    accepted = score(block, arm.solve(block, trial))
                    if type(accepted) is not bool:
                        raise TypeError("score must return a bool")
                    outcome = "scored"
                except AllowanceExceeded:
                    accepted, outcome = False, "allowance_exhausted"
                if trial._failed:
                    raise ProviderError("trial has an unverified receipt")
                _append(stream, {
                    "kind": "trial", **key, "accepted": accepted, "outcome": outcome,
                    "calls": trial.calls, "input_tokens": trial.input_tokens,
                    "output_tokens": trial.output_tokens, "cost_usd": str(trial.cost),
                    "wall_seconds": time.perf_counter() - start,
                })
                spent += trial.cost
                added += 1
        return RunResult("complete", added, spent)


def reconcile(checkpoint: Path, block: str, arm: str, *, verified_cost_usd: str):
    """Charge an interrupted trial after checking provider billing; allow its replay."""
    cost = usd(verified_cost_usd)
    with checkpoint.open("r+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _, _, pending = _state(_load(stream)[1:])
        if pending != (block, arm):
            raise ValueError("no matching interrupted trial")
        stream.seek(0, os.SEEK_END)
        _append(stream, {"kind": "reconcile", "block": block, "arm": arm, "cost_usd": str(cost)})


def read_checkpoint(checkpoint: Path):
    """Return the design, trial rows, total accounted spend and pending trial key."""
    with checkpoint.open(encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
        manifest, *events = _load(stream)
        if manifest.get("kind") != "manifest" or manifest.get("schema") != 1:
            raise ValueError("unsupported checkpoint manifest")
        return manifest, *_state(events)
