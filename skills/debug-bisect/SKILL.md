---
name: debug-bisect
description: Reproduce a regression, isolate its trigger with Git bisect, and prove the fix with a failing test before touching production code.
---

# Debug by elimination

## Why this exists / Before vs After

- **Before:** “Timeouts started after the last release. I increased retries.”
- **After:** “One request hits the deadline only when the cache is empty. Bisect isolated the cache-key change; restoring the tenant component fixes the failing test without changing retry policy.”

## 1. Reproduce before editing

- Record the failing revision, runtime, dependency versions, input, command, expected behavior, and actual failure signature. Preserve a redacted trace.
- Reduce to the smallest input and command that fail for the same reason. Remove network, data, concurrency, and setup dependencies one at a time; keep anything required to trigger the bug.
- Run the exact command on the reported bad revision and, if available, on a known-good revision in equivalent environments. Compare the actual assertion or trace, not just the exit code.
- For intermittent failures, fix the seed or timing if possible; otherwise measure failures across repeated trials and define a classification rule. Mark ambiguous trials inconclusive. If you cannot reproduce the reported failure, stop before editing production code and name the evidence you need.

## 2. Bisect a known-good to known-bad range

- Check for shallow history with `git rev-parse --is-shallow-repository`. Obtain the needed history before proceeding. Leave the original working tree untouched.
- Put the reproducer outside the checkout or use a caller-supplied harness so the same test survives revision changes. Rebuild from a clean state per revision, using that revision's dependencies.
- Qualify the harness on both endpoints. Return `0` for good, `1` for the target failure, and `125` for untestable revisions (including setup failures and ambiguous flakes). Use `128` to abort on a harness error rather than marking a revision bad.
- Set `GOOD` and `BAD` to the verified revisions. Substitute unused paths below and run from a shell at the repository root:

```sh
git worktree add --detach /absolute/path/bisect-worktree "$BAD"
cd /absolute/path/bisect-worktree || exit
git bisect start "$BAD" "$GOOD"
git bisect run /absolute/path/repro.sh
git bisect log
git bisect reset
```

- Save the bisect log before resetting. Reset even if the search aborts; remove the temporary worktree when done without forcing removal of unreviewed files.
- Recheck the first bad commit and its relevant parent with the same harness. On merge commits, inspect each parent before attributing the change. If skips leave multiple candidates, report the narrowed range, not a culprit. If no reliable good revision exists or the failure recurs non-monotonically, trace the failing path instead and report why bisect could not identify a first bad revision.

## 3. Keep a falsifiable hypothesis log

| Hypothesis | Prediction | One discriminating check | Observation | Status |
| --- | --- | --- | --- | --- |
| Cache key drops tenant on misses | Two tenants with the same resource ID produce the same key on the miss path | Trace both lookups through the miss path | Same key on misses; distinct keys on hits | Supported |

- Write the prediction before running the check. Prioritize code paths proven reachable in the reported environment. Change one variable per check and try to disprove the leading hypothesis.
- Treat the first bad commit as a boundary, not the root cause. Trace the causal chain from the triggering input to the incorrect result; state any unverified link.

## 4. Prove the fix

1. Add the smallest useful regression test to the existing suite **before editing production code**. Run it on the buggy code and capture the expected red assertion. A compile or setup error does not count.
2. Make the smallest production change that addresses the causal mechanism. Do not weaken the assertion or hide the symptom with retries.
3. Run the same test and original reproducer on the patched revision, then run neighboring tests. Check an unaffected control case. If you cannot show red then green, do not claim the fix is verified.
4. Hand off the repro command, good/bad revisions or remaining range, root cause and evidence, red/green outputs, and any remaining uncertainty.
