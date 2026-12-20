---
name: oss-launch-kit
description: Turn a prototype into a share-ready open-source repository with verified README claims and visuals, licensing, CI, reproducible benchmarks, and packaging.
---

# OSS launch kit

1. **Pick the release surface.** Identify the audience, supported platforms, primary use case, and one quickstart. Check from a clean checkout what actually works. Audit tracked files and assets for secrets, internal endpoints, identifiers, private data and third-party rights before making anything public.
2. **Write the README around evidence.** Lead with a one-line pitch and a current, sanitized screenshot, plot, or demo for the main workflow. Include install, a copy-paste quickstart with expected output, test and benchmark commands, support limits, license, and links to deeper docs. Link each numeric claim to a run artifact and record the version, environment, and sample. Remove stale, cherry-picked, or unverified numbers.
3. **Make benchmarks repeatable.** Provide a fast offline smoke test and a separate full-run command. Pin versions, fixtures, seeds, configurations and (if applicable) model identifiers and rate date. Describe required hardware and credentials and expected runtime/spend. Ship raw or sanitized outputs plus a command that regenerates the tables/plots.
4. **License and automate.** Add the owner-approved license and any required notices; don't guess authorship or relicense dependencies. Add CI for pushes and PRs on the platform the project actually needs. Run tests, the build, and a minimal smoke from clean inputs; inspect hosted CI and fix failures rather than substituting local checks for green CI.
5. **Package and verify.** Produce the installable artifact, binary or documented source distribution appropriate to the project. From a fresh environment, install the built artifact (not just the checkout), run its quickstart, verify links and visuals, and confirm provenance/version and contents. Prepare release notes covering scope, compatibility and known limitations.
6. **Hand over a release candidate.** Return the exact verification commands and outcomes, package path, and remaining blockers. Publish, tag, or change visibility only with authorization.

**Example:** [Friend Bets PR #4](https://github.com/NoahLundSyrdal/betting/pull/4) added a cropped simulator screenshot, MIT license, and native macOS Swift test CI. Reuse those concrete patterns; verify hosted checks independently rather than treating the PR's local test result as CI evidence.
