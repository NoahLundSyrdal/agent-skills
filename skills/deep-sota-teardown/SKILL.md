---
name: deep-sota-teardown
description: Compare leading implementations using code traces, comparable benchmarks, dated pricing, and user pain to choose what to build next.
---

# Tear down the implementation, not the landing page

## Why this exists / Before vs After

- **Before:** “Competitor A has more stars and calls itself enterprise-ready. Build feature parity.”
- **After:** “A makes batch retries cheap but opaque. Maintainers confirm the same retry complaint in multiple issues; build run-level retry visibility before adding more integrations.”

## 1. Fix the comparison before looking at results

- Name the buyer or operator, their job, and a decision the teardown must support. Choose the current baseline and two or three relevant alternatives; explain each inclusion.
- Pin a version, commit, date, and deployment tier for each. Define the common workload and what counts as success before running benchmarks or ranking alternatives.
- Label every material claim **observed** (your measurement or direct code evidence), **reported** (vendor or user), **inferred** (with reasoning), or **unknown**. Link commit permalinks, docs, pricing pages, issues, or raw runs beside the claims.

## 2. Trace one real request or job

- Start at the public entry point. Follow dispatch, workers, state, retries, and output through actual calls and configuration. Record the default path and distinguish optional enterprise features from defaults.
- Map deployment units, trust boundaries, identity, tenant/data separation, fault containment, and what is shared. Identify how isolation is configured and enforced from documented controls or code. Do not infer guarantees from the presence of a dependency. Use source and normal supported behavior; do not probe live targets or attempt bypasses.
- Draw one path per implementation or annotate a shared diagram where they diverge. Cite the files and symbols that establish the differences.

## 3. Measure and price the same job

- Run pinned versions in disposable environments with matched workload, hardware, concurrency, and warm/cold state. Inspect untrusted setup scripts before running them and keep credentials and unrelated files out of the environment.
- Capture correctness, errors/timeouts, and workload-relevant latency, throughput, or resource use. Keep warm-up separate, repeat trials, report sample sizes and units, and attach exact commands and raw data. If setups cannot be matched, show results separately and do not rank them as equivalent.
- For hosted alternatives, record plan, region, currency, date, billing unit, quotas, and overages. Calculate a transparent example bill from the same monthly workload; separate self-hosted infrastructure and operational assumptions. Mark quote-only or unknown prices rather than guessing.

## 4. Mine real pain without counting anecdotes as market share

- Search public GitHub Issues for the workflow and likely failure modes. Record filters, date range, sampled count, and how results were selected. Read both open and closed issues, including maintainer replies and fixes.
- Merge duplicates into themes; record distinct threads and corroboration, impacted versions, workarounds, and whether current releases resolve the problem. Link representative threads. Treat no public issues as missing evidence, not proof users are happy.

## 5. Turn the matrix into a decision

| Dimension | Baseline | Alternative A | Alternative B | Decision impact |
| --- | --- | --- | --- | --- |
| Execution and isolation defaults | | | | |
| Correctness and measured workload | | | | |
| Cost at stated monthly volume | | | | |
| Recurring user pain and workaround | | | | |
| Deployment and maintenance burden | | | | |

- Put the evidence and caveats in the cells; use “unknown” and “not comparable” deliberately. Do not award points for an unverified claim.
- Propose at most three bets in priority order. For each, name the underserved workflow, evidence, smallest change, estimated effort, success threshold, and cheap test that could kill the bet. Name what not to build and what missing evidence would change the decision.
