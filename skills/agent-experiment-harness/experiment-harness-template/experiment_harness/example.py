"""Offline demo: python -m experiment_harness.example --output demo-output."""

import argparse
from pathlib import Path

from .providers import Price, Reply
from .report import write_report
from .runner import Allowance, Arm, Block, run


class MockArithmetic:
    def input_bound(self, model, prompt):
        return len(prompt.split())

    def complete(self, model, prompt, max_output_tokens):
        mode, left, _, right = prompt.split()
        a, b = int(left), int(right)
        answer = a + b - int(mode == "draft" and a % 2 == 0)
        return Reply(str(answer), self.input_bound(model, prompt), 1)


def direct(block, trial):
    return trial.complete(f"draft {block.task}")


def verify(block, trial):
    trial.complete(f"draft {block.task}")
    return trial.complete(f"check {block.task}")


def score(block, text):
    left, _, right = block.task.split()
    return text.strip() == str(int(left) + int(right))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("demo-output"))
    args = parser.parse_args()
    mock = MockArithmetic()
    price = Price("1", "4")
    blocks = [Block(f"sum-{i}", f"{i} + 10", i) for i in range(1, 7)]
    arms = [Arm("direct", mock, "mock-v1", price, direct), Arm("verify", mock, "mock-v1", price, verify)]
    checkpoint = args.output / "trials.jsonl"
    result = run(checkpoint, blocks, arms, score, Allowance(2, 8, 4, "0.000050"),
                 total_budget_usd="0.001", seed=42, revision="arithmetic-demo-v1")
    print(f"{result.stop}: added {result.added} trials, estimated cost ${result.spent_usd:.6f} (mock; no API bill)")
    for path in write_report(checkpoint, args.output):
        print(path)


if __name__ == "__main__":
    main()
