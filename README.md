# Agent Skills

Give your coding agent a procedure you can read, not another vague prompt.

Seventeen inspectable `SKILL.md` playbooks for coding agents: research workflows, engineering workflows, technical writing and launches, and curated community skills with upstream attribution. Each one is a Markdown procedure you can read, version, and delete like any other project file. Skip this if you want an always-on rule set; a skill only helps when the task matches its trigger.

## Quick start

Run from the root of the project you want the skill in (not this repo). The [`skills`](https://github.com/vercel-labs/skills) installer needs Node.js 22.20+.

```sh
npx skills add NoahLundSyrdal/agent-skills --skill exitcheck -a devin -a claude-code -a codex -a cursor -y
```

Expected result: real files in `.agents/skills/exitcheck/`, symlinks to it at `.claude/skills/exitcheck` and `.devin/skills/exitcheck`, and a `skills-lock.json` that pins the source commit. Then ask your agent: "Use exitcheck before you tell me this task is done."

Drop `--skill exitcheck` to install all seventeen. Drop `-y` to pick skills and agents interactively.

No Node: copy any `skills/<name>/` directory into `.agents/skills/` (Devin, Codex, Cursor) or `.claude/skills/` (Claude Code), or point your agent at the `SKILL.md` file.

### What was checked, per agent

Checked on 2026-12-20, Ubuntu, Node 24.22, `skills` 1.11.0, against this repo's `main`. "Lists the skill" means the agent's own CLI reported `exitcheck` after the install; it does not mean a model run used it well.

| Agent | `-a <agent>` alone writes to | Discovery check | Status |
| --- | --- | --- | --- |
| Devin CLI 3000.17.27 | `.devin/skills/` | `devin skills list` shows `/exitcheck` (also from `.agents/skills/`) | Lists the skill |
| Claude Code 2.1.353 | `.claude/skills/` | init event of `claude -p --output-format stream-json --verbose` lists `exitcheck` under `skills` | Lists the skill |
| Codex CLI 0.179.0 | `.agents/skills/` | `codex debug prompt-input` lists `exitcheck` under "Available skills" | Lists the skill |
| Cursor | `.agents/skills/` | None: the Cursor CLI needs a login this check did not have | **Not verified** beyond file placement |

Devin Cloud does not read a laptop install: commit the skill directory to a connected repo, or add this repo as a plugin (the `.devin-plugin/plugin.json` manifest loaded all skills in a Devin Cloud session).

## Before / after demo: no improvement shown

Same fixture, same prompt, same agent and model (Codex CLI with a local `gpt-oss:20b`); the only difference is whether `x-viral-post` is installed. The task: write an X post announcing the [experiment harness starter](skills/agent-experiment-harness/experiment-harness-template/README.md). Scored by the skill's own length linter (limit 280).

| Run | Without the skill | With the skill |
| --- | --- | --- |
| 1 | 409, fail | No post saved (agent ran the linter on two drafts, then stopped) |
| 2 | 280, pass | 294, fail (agent never opened the skill) |

In these runs the skill did not help: the small local model used it once in two runs and finished the task in neither. Prompt, fixture, outputs, and a rerun script are in [`examples/x-viral-post-demo/`](examples/x-viral-post-demo/README.md). This is a demonstration with two runs per arm, not a benchmark. No hosted model was tested.

## Skills by job

### Research-backed originals (with stdlib scripts & tests)

| Skill | Trigger | Output / helper script |
| --- | --- | --- |
| [`exitcheck`](skills/exitcheck/SKILL.md) | Before an agent declares a task "done" | Blocks completion without concrete evidence; [`verify_artifacts.py`](skills/exitcheck/scripts/verify_artifacts.py) checks git diff, untracked files, and test receipts |
| [`fair-eval`](skills/fair-eval/SKILL.md) | Designing or running LLM / agent benchmarks | Equal-allowance paired blocks, pre-block cost guard, JSONL resume, separate accuracy/cost/time tables; [`check_eval_protocol.py`](skills/fair-eval/scripts/check_eval_protocol.py) |
| [`pr-arch-guard`](skills/pr-arch-guard/SKILL.md) | Reviewing a PR before reading line-by-line diffs | Structural dependency diff and cycle/layering check for Python, TypeScript, and Rust; [`arch_diff.py`](skills/pr-arch-guard/scripts/arch_diff.py) |
| [`agent-experiment-harness`](skills/agent-experiment-harness/SKILL.md) | Planning and running a paired LLM / agent experiment under a budget | Survey, registered comparison, pilot, pre-block budget check, separate accuracy/cost/time report; ships a tested offline [starter harness](skills/agent-experiment-harness/experiment-harness-template/README.md) |
| [`moat-kill-test`](skills/moat-kill-test/SKILL.md) | Evaluating a startup or product idea | Tries to kill the idea with a weekend frontier-agent + `SKILL.md` clone, then requires a compounding moat ([rubric](skills/moat-kill-test/references/rubric.md)) |

### Developer workflows

| Skill | Trigger | Output / helper script |
| --- | --- | --- |
| [`debug-bisect`](skills/debug-bisect/SKILL.md) | Fixing a non-obvious bug or regression | Minimal repro first, `git bisect` range, falsifiable hypothesis log, failing regression test before patching |
| [`zero-fluff-readme`](skills/zero-fluff-readme/SKILL.md) | Writing or rewriting a repo README for launch | Verified commands, real numbers, architecture diagram, and [`lint_readme.py`](skills/zero-fluff-readme/scripts/lint_readme.py) to catch AI-slop clichés and broken links |
| [`deep-sota-teardown`](skills/deep-sota-teardown/SKILL.md) | Comparing your tool against SOTA / competitors | Isolation/architecture trace, matched benchmarks, dated pricing, GitHub Issue pain-point mining, ranked roadmap |
| [`ship-hardener`](skills/ship-hardener/SKILL.md) | Pre-launch hardening of a prototype repo | Edge-case tests, secret/security scan, packaging/CI check, license audit, one-command clean repro |
| [`oss-launch-kit`](skills/oss-launch-kit/SKILL.md) | Turning a prototype into a share-ready open-source repo | Evidence-first README, repeatable benchmarks, license and CI, a package installed from a fresh environment, release-candidate handover |

### Technical writing and launches on X

| Skill | Trigger | Output / helper script |
| --- | --- | --- |
| [`x-viral-post`](skills/x-viral-post/SKILL.md) | Turn a repo, PR, benchmark, or research finding into a post | Proof-first post or short thread, [ranking sources](skills/x-viral-post/references/distribution.md), and a tested [draft linter](skills/x-viral-post/scripts/lint_x_post.py) |
| [`x-launch-kit`](skills/x-launch-kit/SKILL.md) | Launch an OSS project or developer product | Demo spec, main post, proof reply, first-hour response plan, and a quote-post follow-up |
| [`x-post-teardown`](skills/x-post-teardown/SKILL.md) | Examine a post that took off and rewrite your draft | Evidence vs. hypotheses, then Demo/Proof, Contrarian Data, and Builder Story drafts |

### Curated & adapted community skills

Full upstream commits, authors, licenses, and modification notes live in [`ATTRIBUTION.md`](ATTRIBUTION.md).

| Skill | Trigger | Upstream source & license |
| --- | --- | --- |
| [`spec-to-tests`](skills/spec-to-tests/SKILL.md) | Turning an agreed feature spec into an execution plan | Adapted from `obra/superpowers` (`writing-plans`, MIT) |
| [`frontend-art-direction`](skills/frontend-art-direction/SKILL.md) | Fixing a generic UI screen or unclear visual hierarchy | Adapted from `anthropics/skills` (`frontend-design`, Apache-2.0) |
| [`codebase-onboarding-map`](skills/codebase-onboarding-map/SKILL.md) | Tracing an unfamiliar repo or subsystem read-only | Adapted from `addyosmani/agent-skills` (`context-engineering`, MIT) |
| [`postgres-query-profile`](skills/postgres-query-profile/SKILL.md) | Diagnosing a slow Postgres query with plan evidence | Adapted from `supabase/agent-skills` (`supabase-postgres-best-practices`, MIT) |

## Repository layout

```mermaid
flowchart LR
  R[agent-skills/] --> P[.devin-plugin/ & .claude-plugin/]
  R --> S[skills/<name>/SKILL.md]
  S --> SC[scripts/ — stdlib Python tools]
  S --> RF[references/ — rubrics & protocols]
  S --> TS[tests/ — pytest suites]
  R --> V[scripts/validate_skills.py]
  R --> E[examples/ — before/after demo]
  R --> L[launch/ — launch drafts]
```

## Verify locally

Helper scripts use only the Python standard library. The tests need `pytest`, and the experiment harness starter needs `matplotlib` (`python3 -m pip install pytest matplotlib`). Run from the repo root:

```sh
python3 scripts/validate_skills.py
python3 skills/zero-fluff-readme/scripts/lint_readme.py README.md
```

Result on 2026-12-20 (Python 3.10, Ubuntu): 17 skills validated, 44 tests passed, README lint clean.

## Limitations

- Cursor discovery is not verified (see the table above), and no agent was tested on Windows or macOS.
- The discovery checks show that each CLI lists the skill. Only the demo above ran a model with a skill, and it showed no benefit with a small local model.
- Several "research basis" links in `exitcheck`, `fair-eval`, `pr-arch-guard`, `agent-experiment-harness`, `oss-launch-kit`, and the harness starter README point to repositories that were private on 2026-12-20 (`NoahLundSyrdal/exitcheck`, `negative-results-lab`, `headroom-lab`, `betting`, `blueprint_plugin`). Until they are public, treat those skills as procedures, not as published evidence.
- A skill is instructions with your agent's full permissions. Read it before you install it.

## License & attribution

Original skills, scripts, and tooling in this repository are MIT licensed ([`LICENSE`](LICENSE)). Adapted community skills retain their upstream MIT / Apache-2.0 licenses in their respective directories and are documented in [`ATTRIBUTION.md`](ATTRIBUTION.md).
