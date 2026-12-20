# Experiment Harness Starter

An offline-first Python starter for paired LLM experiments. Give every arm the **same maximum allowance**, let each stop naturally, and measure what it actually used. No provider account is needed for the demo or tests.

## Quickstart

Requires Python 3.10+ on macOS or Linux (the checkpoint uses POSIX file locks).

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest
python -m experiment_harness.example --output demo-output
python -m experiment_harness.example --output demo-output  # resumes; adds zero trials
```

The example compares one mock call against two on the same six arithmetic fixtures. The demo outcomes and prices are synthetic, not benchmark evidence or API charges. It writes:

- `trials.jsonl`: design manifest, trial start markers and completed receipts.
- `report.md`: separate accuracy, estimated cost and wall-clock tables, plus paired accuracy differences.
- `pareto.png`: accuracy vs. mean estimated cost and accuracy vs. median wall time. The lines trace the empirical nondominated points; neither is a composite score.

## Adapt it to your study

1. **Survey first.** Read current primary literature and Noah's prior experiments. State the gap, falsifier, strongest practical baseline, deterministic acceptance rule, planned sample, and budget. Use a few pairs to qualify the harness before touching the headline set.
2. **Register blocks and arms.** See [the example](experiment_harness/example.py). Each `Block(id, task, seed)` is one fixture and repeat; use a unique ID per repeat. Each `Arm(name, provider, model, price, solve)` gets the same block and the same immutable `Allowance`; the runner deterministically shuffles arm order within each block. Put your baseline first in the arm list for reporting. Give each arm fresh mutable state or its own workspace.
3. **Meter all calls.** Implement `solve(block, trial) -> str` using `trial.complete(prompt)` for **all** model calls, including planners and reviewers. Implement `score(block, answer) -> bool` as a deterministic, preferably held-out verifier. The shared allowance caps calls, per-call input and output tokens, and trial USD. No padding, discretionary cap reductions, or forced calls. If an arm can submit a valid partial result on `AllowanceExceeded`, catch it and submit that result; otherwise the runner records a failed, allowance-exhausted trial. If a baseline is unfairly cut short in the pilot, raise the common ceiling and rerun all arms under the new design.
4. **Check the cap before starting a block.** Before any missing arm starts, the runner reserves room for `number of missing arms × per-arm USD cap` against `total_budget_usd − accounted spend`. This conservative projection may stop early but will not start a pair by assuming the second arm will be cheap. It does not charge the projection: the next block uses the cost actually metered or reconciled. Log the returned stop reason, and report how many blocks were planned and completed.
5. **Report separately.** Compare only complete blocks; the report also discloses excluded rows and the study's full accounted spend. Wall time includes arm execution, retries and local scoring, not queue or checkpoint time. Bootstrap intervals resample whole independent blocks; for repeated or related fixtures use a task-level cluster bootstrap or a preregistered alternative. Call out incomplete, inconclusive and negative results.

### Live providers

Use one adapter per endpoint and a pinned rate per model, for example:

```python
import os

from experiment_harness.providers import OpenAICompatible, Price

# Define model_input_upper_bound(model, prompt) using the provider's tokenizer
# and a conservative margin for server framing, wrappers or hidden prompt tokens.
client = OpenAICompatible(
    base_url=os.environ["LLM_BASE_URL"],  # e.g. https://api.openai.com/v1
    api_key=os.environ["LLM_API_KEY"],
    count_input_upper_bound=model_input_upper_bound,
    output_limit_field="max_completion_tokens",  # some APIs require "max_tokens"
)
prices = {
    os.environ["LLM_MODEL"]: Price(os.environ["LLM_INPUT_USD_PER_M"],
                                  os.environ["LLM_OUTPUT_USD_PER_M"]),
}
```

The text-only Chat Completions adapter uses reported prompt/completion tokens, applies USD per million tokens, and retries only HTTP 429 with bounded exponential backoff. Confirm 429 is unbilled for the selected provider or set `retries=0`. Timeouts, other HTTP errors, missing usage and out-of-bounds receipts stop the run; an ambiguous request is not silently retried. No keys, raw prompts or completions are written to the checkpoint. The transport, adapter or price table can be swapped without changing the runner.

For real spend ceilings, validate the model's input bound, output cap (including reasoning tokens where applicable), and use rates that bound all charges on that endpoint. This starter does not account for cache tiers, request fees, tools, compute outside the adapter, or concurrent consumers of the same provider account. It reports rate-card estimates, not invoices. Reconcile those cases explicitly or extend the meter before using it to control spend.

### Resume and interrupted spend

Re-run with the same checkpoint and design to skip completed `(block.id, arm.name)` keys. The manifest fingerprints fixtures, order seed, allowance, model rates, and your `revision`; change the revision when code, provider settings, or scorer change, and use a fresh checkpoint. The cumulative budget is deliberately not part of the fingerprint, so an approved budget increase can continue the exact design.

An fsynced start without a trial receipt means the last attempt may have been billed. The runner refuses to resume until you verify that entire attempt's bill. Use `read_checkpoint(path)` to identify the pending key, then call `reconcile(path, block_id, arm_name, verified_cost_usd="...")`. This adds the verified charge and allows **only the unfinished trial** to be replayed. If you cannot verify the charge, leave the checkpoint blocked. A malformed/truncated line also fails closed; preserve the original log and verify the billing and last intact record before repairing a working copy. Keep checkpoints on a local filesystem and use a single runner per file.

## Design provenance

- [Negative Results Lab](https://github.com/NoahLundSyrdal/negative-results-lab): `docs/RESEARCH.md`, `docs/PREREG.md`, `docs/PREREG_R3.md`; `r3_replication.py` keys on system/repeat/arm and projects the remaining block from observed arm means (falling back to the full cap) before a second per-build guard. This starter uses the full remaining block cap up front. `analysis.py` bootstraps task/seed pairs.
- [Headroom Lab](https://github.com/NoahLundSyrdal/headroom-lab): `docs/RESEARCH.md`, `docs/PREREG.md`; `headroom/iteration.py` matches fixtures, planner inputs and caps, rotates arm order, and validates resume manifests and fixture fingerprints. `headroom/provider.py` reserves before dispatch and settles against provider receipts across Chat, Responses and mock adapters. This starter keeps just Chat Completions and a serial checkpoint.
