# Demo: one prompt, with and without `x-viral-post`

A demonstration, not a benchmark. Two runs per arm on 2026-12-20. **It does not show the skill helping.**

## Setup

- **Fixture:** [`fixture/`](fixture/) is a copy of the experiment harness starter [README](../../skills/agent-experiment-harness/experiment-harness-template/README.md) and the `report.md` its offline example writes.
- **Prompt:** [`prompt.txt`](prompt.txt), identical in both arms.
- **Agent and model:** Codex CLI 0.179.0 driving `gpt-oss:20b` through Ollama on a CPU-only Ubuntu machine, default settings, `--sandbox workspace-write`.
- **Only difference:** the with-skill arm runs `npx skills add NoahLundSyrdal/agent-skills --skill x-viral-post -a codex -y` first (source commit `df83e66`).
- **Scoring:** [`lint_x_post.py`](../../skills/x-viral-post/scripts/lint_x_post.py) on the saved `post.txt`. It checks length and first-line style. It does not judge whether a post is good.

A small local model was used because no hosted-model credential was available. A stronger model may behave differently; that was not tested.

## Results

| Run | Arm | Weighted length (limit 280) | Lint | What the agent did |
| --- | --- | --- | --- | --- |
| 1 | baseline | 409 | fail | Wrote one post |
| 1 | with-skill | none | no `post.txt` | Read the bundled linter, ran it on two drafts (573, then 356), then stopped without saving a post |
| 2 | baseline | 280 | pass | Wrote one post |
| 2 | with-skill | 294 | fail | Wrote one post; never opened `SKILL.md` or the linter |

Every post that was written scored 2/4 on the first-line check, opened with "🚀 Introducing", and cited no number from the report.

Outputs: [`runs/`](runs/). Each arm has `post.txt`, `lint.txt`, the agent's final message where it produced one, and `commands.txt` (the shell commands the agent ran, with the output directory shown as `<out>`).

## What this shows

- The install put the skill where Codex lists it, but the model used it in one of two runs and finished the task in neither.
- In the one run where the model ran the linter, it saw the over-limit error and shortened the draft. That is the only sign of the skill changing behavior.
- Four runs cannot separate the skill's effect from run-to-run variation. Run 1 was not discarded; run 2 was a full rerun of both arms after run 1's with-skill arm saved nothing.

## Reproduce

Needs Node.js 22.20+, Codex CLI, Python 3.8+, and Ollama serving `gpt-oss:20b` (13 GB) with `OLLAMA_CONTEXT_LENGTH=32768`. No account or API key. About 10 minutes for both arms on CPU.

```sh
ollama pull gpt-oss:20b
examples/x-viral-post-demo/run.sh /tmp/x-viral-post-demo
```

Outputs vary between runs. To try a hosted model after `codex login`: `CODEX_ARGS="--model <name>" examples/x-viral-post-demo/run.sh`.
