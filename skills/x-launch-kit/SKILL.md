---
name: x-launch-kit
description: Plan a proof-first open-source or developer product launch on X (Twitter), from demo asset and copy to reproducible self-reply, first-hour conversations, and follow-up.
---

# X Launch Kit

Turn a release into something a builder can understand, test, and ask about. Produce a launch packet for the author; do not post, schedule, or coordinate engagement.

1. **Pick one job and one audience.** Choose the success action (run the example, install the package, try the hosted demo, or reproduce a result). Name the reader and the task they already do. Read the release tag or commit and check the landing page and install path from a clean environment where feasible. Verify availability, supported platforms, baseline, and any public numbers. If a link is private or the happy path is untested, mark launch blocked or narrow the claim; don't fake a successful run.
2. **Storyboard the proof before drafting.** Use a native 10–25 second clip when the action matters: open on the recognisable problem or result, show one real input and the action, then hold on output long enough to read. Crop to the relevant terminal or UI, make text readable at phone width, and use captions or labels so it works muted. Use a single before/after screenshot or chart for a static result: matched conditions, visible labels and units, no tiny text, and descriptive alt text. Check the rendered asset at phone width. Remove tokens, customer data, internal paths, and private tabs. These are editorial specs, not platform limits or a guaranteed media boost.
3. **Write the post and the proof reply together.** In the main post name what shipped, who it helps, and show the result or one scoped measurement with the asset attached. Cut feature lists and generic asks for stars. Self-reply with the version, shortest tested install/repro command, expected output, and one tagged release, README, or demo link. Add a caveat if it changes interpretation. If the primary job is a click, put the URL in the main post and use the reply for the repro; that choice is about friction, not a verified ranking penalty. Keep each post within 280 weighted characters; use the `x-viral-post` linter if installed.
4. **Choose a window the author can support.** Use the target audience's time zone and past account data if available. With no data, pick a plausible overlap with the author's availability and label it a hypothesis; there is no universal best time. Before release, check the public artifact and prep answers on install, scope, comparison, and known limits. At T+0, the author posts and adds the proof reply. During the first hour, answer substantive questions with a command, source, diagnosis, or explicit unknown; prioritize broken repros, correct errors visibly, and ask people who hit a real issue for environment details. No canned thanks loops, engagement pods, or self-replies written just to add comments. The hour is a support window, not a proven distribution threshold.
5. **Quote the original when you have new proof.** Draft a conditional quote-post for the next day or two, or whenever evidence arrives: a corroborating run, a fix prompted by a reply, an unexpected use case shared with permission, or a failed edge case and what changed. Lead with the new fact; don't re-announce. If nothing changed, skip it. Log first-hour and next-day qualified replies and the chosen outcome (e.g., demo starts or visits) if measured; separate it from views.

## Deliver

- **Launch brief:** audience, one job, version/commit, verified claim and caveat, success action.
- **Asset brief:** clip shot list or screenshot crop, labels and captions/alt text, checks still needed.
- **Copy:** main post, self-reply with proof/repro, and conditional quote-post with the evidence it needs.
- **Run of show:** selected time and time zone, why now, reply owner and first-hour plan, measurements and any launch blockers.

## Example (illustrative)

**Main:** “Logtail v0.4 can skip a corrupt JSONL row without losing the rest of the batch. In this clip, row 2 fails parsing and rows 1 and 3 still land in SQLite.”

**Asset:** Open on a three-row fixture with the middle row highlighted. Run the import once; hold on the skipped-row message and two inserted rows. Caption the action.

**Proof reply:** Put the tagged release and exact sample command here, followed by expected rows and any restrictions on input format. Don't call it verified until both the command and URL check out.

**Quote follow-up:** Only if someone reproduces a different failure and the maintainer ships a fix, show that new fixture and name the version that fixes it.
