from pathlib import Path

import pytest

from experiment_harness.providers import Price, ProviderError, Reply
from experiment_harness.runner import Allowance, Arm, Block, read_checkpoint, reconcile, run


class Mock:
    def __init__(self):
        self.prompts = []
        self.fail_on = None

    def input_bound(self, model, prompt):
        return 1

    def complete(self, model, prompt, max_output_tokens):
        self.prompts.append(prompt)
        if len(self.prompts) == self.fail_on:
            raise ProviderError("lost receipt")
        assert max_output_tokens == 2
        return Reply("yes", 1, 1)


@pytest.fixture
def study(tmp_path):
    provider = Mock()
    seen = []

    def make_arm(name, calls):
        def solve(block, trial):
            seen.append((name, block, trial.allowance))
            for i in range(calls):
                answer = trial.complete(f"{block.id}/{name}/{i}")
            return answer

        return Arm(name, provider, "mock", Price("1000000", "1000000"), solve)

    path = tmp_path / "trials.jsonl"
    blocks = [Block("task-1", "same prompt", 99), Block("task-2", "other prompt", 100)]
    cap = Allowance(2, 1, 2, "6")

    def execute(budget, *, revision="v1", direct_calls=1):
        return run(
            path, blocks, [make_arm("direct", direct_calls), make_arm("check", 2)],
            lambda block, answer: answer == "yes",
            cap, total_budget_usd=budget, revision=revision, seed=42,
        )

    return execute, provider, seen, path, blocks, cap


def test_pre_block_guard_never_starts_an_unfunded_pair(study):
    execute, mock, _, path, _, _ = study
    stop = execute("11")
    assert (stop.stop, stop.added, stop.projected_block_usd) == ("projected_block_cap", 0, 12)
    assert read_checkpoint(path)[1] == {}
    assert mock.prompts == []


def test_equal_allowance_actual_spend_and_resume(study):
    execute, mock, seen, path, blocks, cap = study
    first = execute("17")
    assert (first.stop, first.added, first.spent_usd) == ("projected_block_cap", 2, 6)
    assert {b for _, b, _ in seen} == {blocks[0]}
    assert all(a is cap for _, _, a in seen)
    second = execute("18")
    assert (second.stop, second.added, second.spent_usd) == ("complete", 2, 12)
    scheduled = list(mock.prompts)
    assert execute("18").added == 0
    assert mock.prompts == scheduled
    rows = read_checkpoint(path)[1]
    for block in blocks:
        assert rows[block.id, "direct"]["cost_usd"] == "2"
        assert rows[block.id, "check"]["cost_usd"] == "4"
    with pytest.raises(ValueError, match="manifest mismatch"):
        execute("18", revision="v2")


def test_interrupted_trial_must_be_reconciled_and_completed_arm_is_not_replayed(study):
    execute, mock, seen, path, _, _ = study
    mock.fail_on = 1
    with pytest.raises(ProviderError, match="lost receipt"):
        execute("30")
    _, _, _, pending = read_checkpoint(path)
    with pytest.raises(RuntimeError, match="unreconciled"):
        execute("30")
    assert len(mock.prompts) == 1
    reconcile(path, *pending, verified_cost_usd="2")
    spent_before = read_checkpoint(path)[2]
    assert spent_before == 2
    calls_first_arm = {"direct": 1, "check": 2}[pending[1]]
    mock.fail_on = len(mock.prompts) + calls_first_arm + 1
    with pytest.raises(ProviderError, match="lost receipt"):
        execute("30")
    _, rows, _, remaining = read_checkpoint(path)
    assert set(rows) == {pending}
    reconcile(path, *remaining, verified_cost_usd="0")
    count = len(seen)
    assert execute("30").spent_usd == 14
    assert seen[count][0] == remaining[1]
    assert not any(b.id == pending[0] and name == pending[1] for name, b, _ in seen[count:])


def test_exhausted_arm_is_outcome_not_provider_call(study):
    execute, mock, _, path, _, _ = study
    assert execute("30", direct_calls=3).stop == "complete"
    assert len(mock.prompts) == 8
    rows = read_checkpoint(path)[1]
    assert rows["task-1", "direct"]["accepted"] is False
    assert rows["task-1", "direct"]["outcome"] == "allowance_exhausted"


def test_out_of_bound_receipt_leaves_pending_even_if_arm_swallows_error(tmp_path: Path):
    class BadReceipt(Mock):
        def complete(self, model, prompt, max_output_tokens):
            return Reply("yes", 2, 1)

    def solve(block, trial):
        try:
            return trial.complete(block.task)
        except ProviderError:
            return "yes"

    arms = [Arm(name, BadReceipt(), "mock", Price("1", "1"), solve) for name in ("one", "two")]
    path = tmp_path / "bounds.jsonl"
    with pytest.raises(ProviderError, match="unverified receipt"):
        run(path, [Block("test", "prompt", 0)], arms, lambda block, answer: True,
            Allowance(1, 1, 2, "1"), total_budget_usd="2", seed=1, revision="v1")
    _, rows, _, pending = read_checkpoint(path)
    assert not rows and pending is not None
