---
name: exitcheck
description: Verify a coding task against its current Git diff, test receipts, and acceptance artifacts before declaring it done.
---

# Exitcheck

Use at the completion boundary: before telling the user the work is done, handing it off, or opening a PR. Treat your summary as a claim, never as evidence.

1. **Write the acceptance ledger first.** Give every user requirement an ID. For each, name an observable outcome and a check that would fail if the outcome were wrong. Keep the task's required command, negative cases, and UI interactions explicit. Do not trade a user criterion for a convenient smoke test.
2. **Freeze what you intend to hand off.** Pick the pre-task Git base. Inspect staged and unstaged changes, deletions, and non-ignored untracked files. Separate unrelated user changes without resetting, staging, or deleting them. No-change work needs an explicit explanation and artifact, not an empty diff presented as implementation.
3. **Run the checks after the last relevant edit.** Record the actual command, exit code, output, and snapshot with [verify_artifacts.py](scripts/verify_artifacts.py). Use an authorized command and the target project's normal test runner. A check that creates tracked or non-ignored files needs a clean evidence location or a separate test workspace; don't wave away the state change.
4. **Inspect each witness.** Link each criterion to a concrete file or captured output and cite the assertion, source hunk, observed interaction, or trace that establishes it. For UI behavior, exercise the named action and inspect the result; a screenshot of the page loading is not proof. A generated probe is corroboration: when feasible check it against a known-good reference and a negative control before treating failure as decisive.
5. **Decide explicitly.** A broken criterion blocks completion. Missing evidence, stale receipts, or an unavailable environment means *unverified* for the affected criterion. Repair the specific gap or report it. Do not claim more than the witnesses establish. Report `criterion → observed result → evidence path`, exact checks, and remaining unknowns.

Use the [evidence contract](references/evidence.md) for the manifest and commands. A helper pass checks the evidence envelope, not its semantic adequacy or authenticity against a malicious worker.

## Before vs After

**Before:** “Refunds are done. Build passed and the page loads.” The submit action still returns 404.

**After:** “Not done: refund form renders, but submitting a valid refund returns 404. Criteria R1 (render) and R2 (persist refund) have separate witnesses. The captured integration command failed on R2; no success claim until the submit test passes on the delivered diff.”

## Research basis

[ExitCheck's gate](https://github.com/NoahLundSyrdal/exitcheck/blob/da5735305b0c710b1b367fa68660fba96acd83c4/exitcheck/gate.py) separates pass, fail, and unknown at a read-only snapshot. Its [probe follow-up](https://github.com/NoahLundSyrdal/exitcheck/blob/da5735305b0c710b1b367fa68660fba96acd83c4/docs/REPORT.md) found reference validation reduced false rejections on its frozen panel, but left more bad drafts unclassified and did not beat calibrated critique on balanced accuracy. Preserve the evidence/decision distinction rather than forcing every task through one generated probe. [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/) likewise distinguishes executable grading from whether the grader actually represents the task.
