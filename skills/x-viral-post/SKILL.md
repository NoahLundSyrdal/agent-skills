---
name: x-viral-post
description: Turn a repo, pull request, benchmark, research finding, or startup insight into a proof-first X (Twitter) post or short thread. Lint the draft for length, stock openers, and first-post links.
---

# X Viral Post

Write for one technical reader who might try the thing, challenge the result, or save it for a real problem. Draft only; the author decides what to publish.

1. **Read the receipt.** Open the diff, release, run log, paper, or user-supplied evidence. Record the one changed outcome, its baseline and conditions, the artifact a reader can inspect, and one limit. For a startup insight, separate an observed customer behavior from your explanation for it. If you cannot verify a number or reproduce a command, drop the claim, qualify it, or ask for evidence. Don't turn a prototype into a GA announcement or a null result into a win.
2. **Pick the first line.** Lead with the result (`SQLite restore: 12 min → 49 s on the same snapshot`), the failure (`Our retry queue was duplicating payments in the test harness`), or the demo action (`Watch the parser skip the broken row without dropping the batch`). Use the artifact's actual words: names, commands, failure modes, workload. Drop "Here's a thread 🧵", "Unpopular opinion:", "Game-changer", vague "we built something" setups, and fake stakes. Read the first line without the attachment or the next post: can the intended reader tell why it matters?
3. **Choose the smallest shape.** Default to one post: payoff, scope, and visible proof. Use two to four posts only when method, constraints, or reproduction need their own space. Post #1 must stand alone. Give each follow-up a distinct reason to exist: the method and baseline, the failure case or tradeoff, then the reproducible command or artifact. Skip a numbered preamble and don't repeat the hook.
4. **Make the proof easy to inspect.** For a CLI or UI change, show the input and result in a crop or short clip; for data, show axes, units, and the comparison. Include alt text or captions as appropriate. Put a secondary repo/paper link in a proof reply as a testable editorial default, not a ranking rule. If the one job of the post is to get someone to a source, keep the link in the main post; don't make people hunt for it. Invite a specific useful response only if you have a real question (e.g., "Does this reproduce on ARM64?").
5. **Lint and hand off.** Return the copy-ready draft and any self-reply, one suggested attachment (or none), the claim-to-source links separately, and any caveat that still needs the author's check. Treat lint as editing feedback, not a virality predictor. Don't lose a meaningful condition to fit a length target.

## Lint a draft

Save plain UTF-8 text without Markdown fences or "Post #1" labels. Use a line containing only `---` between posts (including a planned self-reply). Run from the repo root:

```sh
python3 skills/x-viral-post/scripts/lint_x_post.py draft.txt
# Or pipe a draft into the same command without a filename.
```

Each post has a 280 weighted-character budget. Detected URLs cost 23 each, including X links. The first line scores one point each for 1–90 weighted characters, no stock phrasing, a detectable literal artifact or metric, and an action/result verb. A clean one-liner can score low; use judgment. Exit `0`: length/input passes (style/link warnings are advisory); `1`: empty or over-limit post; `2`: CLI usage or input read error. The stdlib counter approximates [X's twitter-text rules](references/distribution.md#length): it handles ordinary HTTP(S) links, common bare domains, and common emoji sequences, not the full URL/emoji grammar. For edge cases, confirm in X's composer.

## Before vs after (illustrative)

**Before:** “Unpopular opinion: CI is broken. We built a game-changer. Here's a thread 🧵”

**After:** “Our Linux CI setup fell from 18 s to 3 s after we stopped resolving dev deps on every job. Same lockfile and cold runner, 20 runs each. This doesn't change test time.”

**Proof reply:** Link the PR and raw timings; give the exact two commands that reproduce the comparison.

See [what the published ranking code does and doesn't show](references/distribution.md).
