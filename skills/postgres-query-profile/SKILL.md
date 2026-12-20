---
name: postgres-query-profile
description: Profile one slow PostgreSQL query with plan evidence and a controlled before/after comparison. Use for query, join, or index performance questions, not general database tuning or production changes.
license: MIT
---

# PostgreSQL query profile

1. **Define the baseline.** Get the query shape, representative bind values (redacted when sharing), table sizes and skew, Postgres version, existing indexes, and a target such as elapsed time or buffers read. Check that the query reproduces on authorized, representative local or staging data. Never connect to production or change schemas or settings without explicit approval. If access or safe reproduction is missing, review a redacted plan supplied by the user and mark what can't be measured.
2. **Inspect the plan.** Start with `EXPLAIN` without execution. For a known read-only, side-effect-free query on the authorized test dataset, capture `EXPLAIN (ANALYZE, BUFFERS)` with a bounded statement timeout. `ANALYZE` executes the statement: don't use it on writes, locking reads, or queries with unknown side effects. Record bind values, cache conditions, and whether the query was run previously.
3. **Identify the dominant cost.** Compare estimated and actual rows with loops in mind. Examine rows removed by filters, join fan-out, buffer hits versus reads, and sort or hash spills. Node timings and buffers can include child work; don't sum the whole plan. A sequential scan may be correct when it returns much of a table. Name the evidence for the bottleneck and one alternative explanation.
4. **Test one change.** Choose a minimal query rewrite or an index suited to the predicates and ordering. Run the same inputs and plan capture under comparable conditions; repeat enough to see variation. Confirm the result set and any promised ordering are unchanged. For an index, report storage, write, and rollout costs. Do not apply it to shared infrastructure.
5. **Close with evidence.** Report the baseline and candidate plan nodes, observed runtimes and buffers, conditions and limitations, and a recommendation to keep, revert, or investigate further. Never substitute planner cost for measured latency.

## Attribution

Adapted from Supabase's [supabase-postgres-best-practices](https://github.com/supabase/agent-skills/tree/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices) in [supabase/agent-skills](https://github.com/supabase/agent-skills), commit `c9be0e931b7930f7d02126d04774d904c381e7d7`, under the [MIT License](LICENSE). Draws on [monitor-explain-analyze](https://github.com/supabase/agent-skills/blob/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices/references/monitor-explain-analyze.md) and [query-missing-indexes](https://github.com/supabase/agent-skills/blob/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices/references/query-missing-indexes.md); narrows the catalog to one controlled, evidence-led profiling workflow.
