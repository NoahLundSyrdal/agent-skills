# Agent Skills

Give your coding agent a procedure you can read, not another vague prompt.

Fifteen inspectable `SKILL.md` playbooks for **Devin, Claude Code, Codex, and Cursor**: research-backed originals, engineering workflows, technical writing and launches on X, and curated community skills with upstream attribution.

## Quick start

Install a single skill into your project checkout (requires Node.js 22.20+ for the `skills` CLI):

```sh
npx skills add NoahLundSyrdal/agent-skills --skill exitcheck -a devin -a claude-code -a codex -a cursor
```

Or install all fifteen:

```sh
npx skills add NoahLundSyrdal/agent-skills -a devin -a claude-code -a codex -a cursor
```

No Node or installer needed: copy any `skills/<name>/` directory into `.agents/skills/` (Devin, Codex, Cursor) or `.claude/skills/` (Claude Code), or point your agent directly at the `SKILL.md` file.

## Skills by job

### Research-backed originals (with stdlib scripts & tests)

| Skill | Trigger | Output / helper script |
| --- | --- | --- |
| [`exitcheck`](skills/exitcheck/SKILL.md) | Before an agent declares a task "done" | Blocks completion without concrete evidence; [`verify_artifacts.py`](skills/exitcheck/scripts/verify_artifacts.py) checks git diff, untracked files, and test receipts |
| [`fair-eval`](skills/fair-eval/SKILL.md) | Designing or running LLM / agent benchmarks | Equal-allowance paired blocks, pre-block cost guard, JSONL resume, separate accuracy/cost/time tables; [`check_eval_protocol.py`](skills/fair-eval/scripts/check_eval_protocol.py) |
| [`pr-arch-guard`](skills/pr-arch-guard/SKILL.md) | Reviewing a PR before reading line-by-line diffs | Structural dependency diff and cycle/layering check for Python, TypeScript, and Rust; [`arch_diff.py`](skills/pr-arch-guard/scripts/arch_diff.py) |
| [`moat-kill-test`](skills/moat-kill-test/SKILL.md) | Evaluating a startup or product idea | Tries to kill the idea with a weekend frontier-agent + `SKILL.md` clone, then requires a compounding moat ([rubric](skills/moat-kill-test/references/rubric.md)) |

### Developer workflows

| Skill | Trigger | Output / helper script |
| --- | --- | --- |
| [`debug-bisect`](skills/debug-bisect/SKILL.md) | Fixing a non-obvious bug or regression | Minimal repro first, `git bisect` range, falsifiable hypothesis log, failing regression test before patching |
| [`zero-fluff-readme`](skills/zero-fluff-readme/SKILL.md) | Writing or rewriting a repo README for launch | Verified commands, real numbers, architecture diagram, and [`lint_readme.py`](skills/zero-fluff-readme/scripts/lint_readme.py) to catch AI-slop clichés and broken links |
| [`deep-sota-teardown`](skills/deep-sota-teardown/SKILL.md) | Comparing your tool against SOTA / competitors | Isolation/architecture trace, matched benchmarks, dated pricing, GitHub Issue pain-point mining, ranked roadmap |
| [`ship-hardener`](skills/ship-hardener/SKILL.md) | Pre-launch hardening of a prototype repo | Edge-case tests, secret/security scan, packaging/CI check, license audit, one-command clean repro |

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
```

## Verify locally

All helper scripts use only the Python standard library; tests require `pytest`:

```sh
python3 scripts/validate_skills.py
python3 skills/zero-fluff-readme/scripts/lint_readme.py README.md
```

## License & attribution

Original skills, scripts, and tooling in this repository are MIT licensed ([`LICENSE`](LICENSE)). Adapted community skills retain their upstream MIT / Apache-2.0 licenses in their respective directories and are documented in [`ATTRIBUTION.md`](ATTRIBUTION.md).
