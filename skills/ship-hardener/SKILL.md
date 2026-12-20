---
name: ship-hardener
description: Gate a release on boundary tests, defensive hygiene, installable artifacts, license compliance, and one clean local verification command.
---

# Ship the artifact, not the working tree

## Why this exists / Before vs After

- **Before:** “CI is green. Publish it.”
- **After:** “The clean install caught a missing template in the release bundle. The release gate now builds the bundle, installs it outside the checkout, and runs against the installed artifact.”

## 1. Define the gate

- Record the release candidate revision, target runtimes/platforms, public entry points, artifacts, and required CI jobs. Identify the highest-impact failure modes before adding tests. Set explicit stop-ship criteria and a release owner for any exceptions.

## 2. Test the edges that cost you

- Add table-driven cases around applicable boundaries: empty input, minimum and maximum sizes, malformed data, duplicates, missing files, and dependency timeouts. Cover interruption, retries, and concurrent operations where state can be lost or repeated.
- Fuzz project-owned parsers or state transitions with benign generated inputs in a bounded local harness. Assert invariants (for example, failed writes leave the previous state intact), set a time/iteration budget, and keep seeds or minimized failures as regression tests. Use the stack's existing tooling when available.
- Measure failures and skipped coverage. Never substitute a flaky retry for a reproducible test.

## 3. Remove accidental exposure

- Run the established secret scanner on tracked files, releasable artifacts, and relevant history. Never print raw findings. If a credential is real, block release, revoke or rotate it with its owner, and follow the repository's incident process; removing a line does not revoke it.
- Run the ecosystem's dependency and container scanning tools where applicable. Triage findings by shipped version, actual exposure, severity, and available fix; record any unresolved decision without developing proof-of-concept exploits.
- Review release permissions, safe defaults, auth checks, input limits, and logs for credential or personal-data leakage. Keep release jobs least-privileged and leave production credentials out of tests and builds.

## 4. Verify what users will install

- Build the release artifact from a clean checkout using the repo's standard build and locked inputs. Inspect its contents for missing runtime assets and accidental fixtures, caches, private files, or debug data. Check version and metadata against the intended release.
- Install the artifact into a fresh environment outside the checkout. Run the documented quickstart against that installation and verify its result. Repeat on required platform/runtime combinations or mark them unverified.
- Make CI use the same build and smoke-test path. Verify that required checks pass for the exact release revision and that publishing consumes the tested artifact or verifies an identical build. Do not publish from a pull request or untrusted input.
- Confirm the declared license matches the shipped license text. Inventory bundled dependencies, fonts, assets, and code; include required license texts and notices in the artifact. Block release on missing permission or unresolved obligations; escalate ambiguous licensing.

## 5. Make the check one command

- Expose one documented local command through the repo's existing task runner or a checked-in script. Have it build, install into an isolated environment, and run the smallest representative end-to-end check after the stated prerequisites. Make failures exit nonzero and print the failing stage. Require neither production credentials nor manual configuration.
- Copy that exact command into a fresh checkout and run it from the documented directory. Verify it actually uses the installed artifact, not source fallback. Record revision, environment, and exit status.
- Hand off a go/no-go table: gate, command or evidence, result, owner, and unresolved risk. Stop on a failed required gate; label any accepted exception with its owner and expiry.
