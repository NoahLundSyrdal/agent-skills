---
name: zero-fluff-readme
description: Turn a raw repository into a launch-ready README with a verified quickstart, dated measurements, and an architecture diagram that matches the code.
---

# Make the README earn the clone

## Why this exists / Before vs After

- **Before:** “A robust, seamless platform for processing data.”
- **After:** “Convert CSV to Parquet without uploading your data. Run the sample below to turn one CSV into one Parquet file and inspect the result.”

## 1. Find the product in the code

- Inspect the supported entry points, manifests, example inputs, CI, and license. Pick one reader and one task they can finish in five minutes.
- Open with what it does, for whom, and when not to use it. Follow with Quickstart, Results, Architecture, Limitations, and License. Link to deeper docs rather than duplicating them.

## 2. Run every command you publish

- Start from a fresh checkout or install in a clean environment without local caches, global packages, private files, or developer credentials masking prerequisites.
- State supported OS/runtime versions, tools, working directory, and any genuinely required credentials using placeholder names only. Document required setup before the first dependent command.
- Copy each install and run block out of the finished README and execute it in order, including commands in collapsible sections. Verify the output or artifact, not just exit status. Label untested platforms or remove their commands. Never present an unexecuted snippet as verified.
- Use the package and version users can actually get. Keep the quickstart runnable with checked-in sample input and show the expected result.

## 3. Publish numbers someone else can reproduce

- Run the existing benchmark and relevant test suite at a named revision. Report the date, command, workload, hardware/runtime, units, and test pass/fail/skip counts.
- For performance, give sample size, aggregation (for example, median and p95), and the baseline under the same conditions. Link raw output and the runner when possible. Separate measured facts from claims by others.
- If no benchmark exists, run and report a small representative workload or limit the Results section to verifiable test counts. If a metric cannot be measured, omit the claim and say what was not measured. Never invent results.

## 4. Diagram the path that actually runs

- Trace the quickstart from its entry point through the core component to output. Use a small Mermaid flowchart; label data flow and show external services or trust boundaries only where they exist.
- Match labels to real modules or interfaces. Render the block in the target Markdown renderer and fix syntax, clipping, and unreadable labels.

```mermaid
flowchart LR
    Input[CSV file] --> CLI[CLI]
    CLI --> Writer[Parquet writer]
    Writer --> Output[Parquet file]
```

## 5. Cut claims you cannot show

- Ban these phrases in launch copy: **game changer**, **cutting edge**, **revolutionary**, **seamless**, **robust**, **unlock the power**, **leverage the power**, **effortlessly**, **in today's fast-paced world**, **in the ever-evolving landscape**, **supercharge**, and **next-level**. Replace each with a fact, a limit, or nothing.
- Cut filler intros, fake testimonials, unsupported superlatives, and badges that don't reflect current status. Keep exact API names and code intact.
- Run the bundled linter with Python 3.8+; substitute the actual location of this skill for `<skill-dir>`:

```sh
python3 "<skill-dir>/scripts/lint_readme.py" README.md docs/README.md
```

- Fix reported findings and render the README on the target host. The linter checks single-line Markdown link and image destinations and reference definitions, plus common Markdown heading fragments and quoted HTML IDs in local Markdown files. It skips external and site-root URLs and is not a full Markdown parser; manually check complex markup and renderer-specific anchors.
- Do a last cold read: can a stranger tell what this does, run it, and inspect the evidence?
