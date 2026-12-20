---
name: fair-eval
description: Design and run reproducible agent evaluations with matched allowances, resumable paired trials, and separate quality, cost, and wall-time results.
---

# Fair Eval

Use before comparing models, prompts, agent topologies, or harnesses. Do not launch a paid sweep from a demo or a hunch.

1. **Survey the state of the art first.** Date the search; record task-matched papers, current leaderboards and runnable baselines with links and versions. Compare task coverage, graders, tools, inference allowances, and contamination risks before citing a number. Pick the strongest feasible simple baseline. Record the gap and explain why a weaker or incomparable public baseline is not decisive.
2. **Preregister the contrast.** Pin fixture versions, model/harness, arms, seeded order, independent grading, ceilings, inference unit, metrics, exclusion rules and stopping rule. Pair arms on the same fixture and repeat ID, start from fresh instances, and interleave order when time or load could confound results. Hold tools, information and resource limits equal except where part of the declared treatment. Account for all workers under the arm's total allowance.
3. **Iterate small, then freeze.** Validate the adapter and scorer with offline controls, then use the smallest disjoint pilot that can expose timeouts, leakage and floor/ceiling effects. Where relevant, calibrate eligibility (e.g. Headroom Lab's empirical 20–80% pass@1 band) and report sample size and uncertainty. Freeze before fresh confirmation; do not rescue an empty band by retuning and pooling the data.
4. **Offer equal allowance, never force equal spend.** Let early finishers stop. Retain real token, cost, and elapsed receipts, including overhead/retries; do not pad runs to equalize dollars. Demonstrate a cost/quality tradeoff rather than declaring unused budget unfair.
5. **Guard before every block.** Before launching anything billable, reconcile spend and unresolved reservations. If the shared ledger cannot reserve the worst-case remaining allowance for every arm in the block, stop. Recheck against the cumulative ceiling before each call and enforce each arm's cap at runtime; model-price estimates alone are not a hard limit. Charge pilots and failed attempts too.
6. **Checkpoint and resume by identity.** Append one JSONL record for each terminal attempt keyed by run/config, fixture, repeat, and arm; flush it before proceeding. Lock the writer and durably mark/reserve pending calls. Resume only with the same frozen design, skip recorded keys, and reconcile unsettled spend before retrying anything. Keep failures and partial blocks visible. Never silently erase a bad outcome or treat a partial block as paired data.
7. **Report three separate axes.** Show accuracy/acceptance with denominators and paired uncertainty, actual cost with receipts and missing usage, and elapsed wall time (including parallel overlap, not summed worker time). No combined score. Give planned/completed/failed counts, omitted blocks, stop reason, and results conditional on model, workload, and budget.

See the [protocol contract](references/protocol.md) and [check_eval_protocol.py](scripts/check_eval_protocol.py) for preflight, resume planning, and an offline example. They do not enforce provider limits or launch calls.

## Before vs After

**Before:** “Three agents beat solo by 15%, so switch to swarms.” The swarm got three separate budgets, the solo baseline was weak, and two failed runs disappeared.

**After:** “Under one shared per-build cap in the hypothetical paired rerun, swarm passed 7/10 vs solo 6/10; median cost was $3.10 vs $0.90 and median elapsed time was 105 s vs 80 s. Two of 12 planned blocks remained incomplete and are not in the paired result. The small quality difference doesn't justify a general switch.”

## Research basis

[Negative Results Lab's Round 3 runner](https://github.com/NoahLundSyrdal/negative-results-lab/blob/fe71f97a13ad318dc2f3aac6da0381d8c4018358/src/negative_results_lab/r3_replication.py) checks projected block spend, keeps equal build caps, and persists a pending marker and per-build JSONL; its [report](https://github.com/NoahLundSyrdal/negative-results-lab/blob/fe71f97a13ad318dc2f3aac6da0381d8c4018358/docs/NOTE.md) does not reduce a seven-block study to a single ranking. Use a stricter worst-case block reservation when caps are enforceable. [Headroom Lab's preregistration](https://github.com/NoahLundSyrdal/headroom-lab/blob/c86c237c60e3efb21ca6f4ed0aac73e45e088603/docs/PREREG.md) separates discovery from fresh confirmation, records metered usage, and permits a null comparison when calibration finds no eligible tier.
