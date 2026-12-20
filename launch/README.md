# Launch drafts

Drafts only. Nothing here has been posted. Written on 2026-12-20 with this repo's `x-launch-kit` and `x-viral-post` skills.

- [`x-thread.txt`](x-thread.txt): main post and four self-replies, `---` between posts. Lint: `python3 skills/x-viral-post/scripts/lint_x_post.py launch/x-thread.txt` (all five within 280; first line scores 3/4).
- [`show-hn.md`](show-hn.md): title, URL, and text.

## Launch brief

- **Audience:** engineers who already use Devin, Claude Code, or Codex on real repos.
- **One job:** install one skill and read it. Success action: run the `npx skills add` line.
- **Version:** tag a release before posting and pin the reply to it.
- **Verified claim:** the install command works against the public repo; three agent CLIs list the skill.
- **Caveat that changes interpretation:** no evidence yet that a skill improves model output.

## Blockers to clear before posting

1. **The demo is a null result.** Two runs per arm with a small local model; the skill did not help. Rerun [`examples/x-viral-post-demo/run.sh`](../examples/x-viral-post-demo/README.md) with a hosted model. If it helps, replace post 3 with that result. If not, keep post 3 as written.
2. **Linked research repos are private.** `exitcheck`, `negative-results-lab`, `headroom-lab`, `betting`, and `blueprint_plugin` returned 404 to the public. Publish them or remove the links.
3. **Cursor discovery is unverified.** Post 1 says so. Change it only after a logged-in check.

## Asset

A static screenshot of the results table in the demo README, cropped to the table, readable at phone width. Alt text: "Table of two runs per arm. Without the skill: 409 fail, 280 pass. With the skill: no post saved, 294 fail." No clip: there is no successful action to show yet.

## Run of show

- **Window:** a weekday when Noah can answer replies for an hour. Time is a guess; there is no account data here.
- **First hour:** answer install and path questions with the per-agent table in the README; ask for agent, version, and prompt on any misfire.
- **Quote-post follow-up, only with new evidence:** a hosted-model rerun of the demo (either direction), or a fix prompted by a reply. Lead with the new result. Skip it if nothing changed.
- **Show HN:** submit separately, stay in the thread, do not ask for upvotes.
