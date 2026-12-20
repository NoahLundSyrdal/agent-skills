---
name: agent-experiment-harness
description: Design, pilot, run, and report budget-controlled paired LLM and agent experiments using Noah Lund Syrdal's research protocol.
---

# Agent experiment harness

1. **Survey before building.** Read current primary papers, benchmark protocols, and reference implementations. Read Noah's [Negative Results Lab](https://github.com/NoahLundSyrdal/negative-results-lab) and [Headroom Lab](https://github.com/NoahLundSyrdal/headroom-lab), starting with `docs/RESEARCH.md`, preregistrations, and results. Write the gap, falsifier, strongest baseline, and what would change your mind.
2. **Register the comparison.** Block on the same task, fixture version and repeat/seed. Hold model, evaluator, tools, and other non-treatment inputs fixed, or explicitly define the factor that varies. Reset workspaces per arm. Randomize or counterbalance order reproducibly. Pin the run matrix, acceptance test, outcome handling, stopping rule, and uncertainty method.
3. **Equal allowance, not equal spend.** Give every arm identical registered ceilings; let each finish naturally. Meter planner, router, worker, reviewer and other billable calls. Never shorten a baseline to make a treatment look good or to use the remaining budget. If the pilot ceiling cuts a baseline short of the intended comparison, raise it for **all** arms and rerun under a new design.
4. **Pilot small, then freeze and scale.** Run the deterministic mock, then a few live pairs per arm if approved. Inspect raw receipts for matched fixtures, fresh state, order, parity of caps, stop reasons and genuine failures; interrupt and resume once. Make and document protocol changes before running a fresh held-out headline set.
5. **Check budget before each block.** Price all missing arms using conservative call/input/output bounds. If the whole remainder does not fit, stop before opening it rather than shrinking one arm. Persist manifest and append-only JSONL receipts keyed by block and arm; flush durable progress, reject manifest drift and duplicate keys, skip completed rows, and reconcile ambiguous billing before replaying.
6. **Report accuracy, cost and time separately.** Include paired deltas with uncertainty at the independent fixture/block level, per-arm token and USD usage, and wall-clock summaries. Use Pareto views if helpful; never combine the axes into one score. Disclose stop reasons, missing pairs, failures and limits. Report negative and inconclusive results as plainly as positive ones.

**Starter:** copy the bundled [`experiment-harness-template/`](experiment-harness-template/README.md) into your project and follow its README; start with its offline example and replace the fixture, strategies and verifier before wiring live credentials.
