---
name: x-post-teardown
description: Examine why a technical X (Twitter) post may have outperformed, separate visible craft from unverifiable distribution, and rewrite a builder draft as Demo/Proof, Contrarian Data, and Builder Story.
---

# X Post Teardown

Analyze the post, not the mythology around the account. Draft three different entry points into the user's real work, without borrowing the source author's phrasing.

1. **Capture what can be seen.** Take a permalink or pasted post, its attachment and visible replies, and the user's draft plus proof. Write down date, post age when observed, and visible metrics with that observation date; use “unknown” for missing counts, impressions, private analytics, or inaccessible replies. Compare with several recent posts from the same account, at similar ages and in similar formats, when available. Show the sample size and comparison basis; without one, call it a visible example, not a verified outlier. Don't infer dwell or bookmarks from likes.
2. **Dissect the reading path.** Identify the first-line promise, what the media proves, where the reader gets the payoff, and the moment someone would send it to a teammate or try it. Note where the best visible replies add a question, counterexample, or result. Separate observations from hypotheses; audience size, timing, external amplification, and novelty can explain performance too. Name one plausible alternative explanation and one piece of evidence that would change your judgment.
3. **Write three independent openings and full posts.** Use one underlying fact set. Don't turn a scope limit into a universal claim or invent a team, result, or first-person memory. If an angle needs a missing receipt, mark that draft conditional and state what would unblock it.

   | Angle | What changes |
   | --- | --- |
   | **Demo/Proof** | Start with what the reader can watch or run. Name the input and visible output; add a proposed crop/clip or a runnable proof reply. |
   | **Contrarian Data** | Name the specific assumption the comparison challenges. Front-load the measured reversal or null, then give baseline, conditions, and limit. If there's no comparative evidence, ask for it instead of manufacturing conflict. |
   | **Builder Story** | Open at the bug, bad bet, or constraint. Show the choice and its consequence in the author's voice; skip the life lesson. |

4. **Recommend one and say why.** Check each hook stands alone, distinguish the drafts by evidence order rather than synonyms, and keep each post within 280 weighted characters. Use the `x-viral-post` linter if installed. Give each angle one intended response (try, challenge, or compare notes) and specify the attachment or proof reply. Pick the draft with the strongest receipt for the audience, not a predicted view count.

## Deliver

Return a short teardown with **Observed / Hypotheses / Unknown**, then three copy-ready drafts in the named angles, each with its proof and caveat. Finish with a recommendation and, if useful, one test for a future comparable post.

## Three openings from one fixture (illustrative)

- **Demo/Proof:** “Kill the worker mid-import. Restart it. The cursor resumes on row 40,001 instead of loading the file again.”
- **Contrarian Data:** “More workers didn't fix restart time in our 40k-row test. Persisting the cursor cut recovery from 42 s to 3 s on the same machine.”
- **Builder Story:** “We spent a day tuning worker count. A killed import showed what we'd missed: restarts reread the whole file.”
