# Show HN draft

Not posted. Check the blockers in [`README.md`](README.md) first.

**Title:** Show HN: Agent Skills – 17 readable SKILL.md procedures for coding agents

**URL:** https://github.com/NoahLundSyrdal/agent-skills

**Text:**

I kept giving coding agents the same instructions: don't say "done" without a diff and a test receipt, give every arm of an eval the same allowance, find the commit that broke it before patching. I moved those into Markdown files I can review in Git instead of retyping them per chat.

The repo has 17 skills. Some carry small stdlib Python helpers with tests: a completion check that reads the git diff and test receipts (exitcheck), an eval-protocol checker (fair-eval), a dependency-cycle diff for PRs (pr-arch-guard), a README linter, an X-post length linter, and an offline starter for paired experiments with a pre-block budget check. Four skills are adapted from obra/superpowers, anthropics/skills, addyosmani/agent-skills and supabase/agent-skills; upstream commits and licenses are in ATTRIBUTION.md.

Try one from a project checkout (Node 22.20+), or just read the file:

    npx skills add NoahLundSyrdal/agent-skills --skill exitcheck -a claude-code -y

What I checked: after that install, Devin CLI, Claude Code and Codex CLI each list the skill. For Cursor I only confirmed where the files land. Linux only.

What I have not shown: that a skill makes a model do better. The one before/after demo in the repo (same prompt, Codex CLI with a local gpt-oss:20b, two runs per arm) did not favor the skill: the model used it in one of two runs and finished the task in neither. The runs are committed under examples/ with a rerun script. I have not run it with a hosted model.

Feedback I'd find useful: when does a skill like this save you work over project instructions or a short prompt, and when does it trigger at the wrong time? If you rerun the demo with another model, I'd like to see both outputs whichever way it goes.
