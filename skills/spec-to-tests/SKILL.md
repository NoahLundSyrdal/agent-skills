---
name: spec-to-tests
description: Turn an agreed feature spec into a file-by-file implementation plan with acceptance tests and red-green checks. Use before multi-step feature work, not for diagnosing an existing failure.
license: MIT
---

# Spec to tests

Deliver a plan another engineer can execute without this conversation. Do not change implementation code during planning.

1. **Set the contract.** Restate the user-visible outcome, non-goals, and acceptance criteria. Give each criterion an ID. Identify boundaries and invariants such as compatibility or migration behavior. Ask about ambiguities that change the expected behavior; list reversible assumptions explicitly.
2. **Ground the plan in the repo.** Locate entry points, interfaces, a comparable implementation, test fixtures, and the documented test commands. Mark paths as existing or proposed. Identify the smallest observable slice and any prerequisite work. Split unrelated subsystems into separate plans.
3. **Write independently reviewable tasks.** For each task include dependencies, criterion IDs, exact paths and proposed symbols, key inputs and expected outputs, and a focused command. Fold setup into the slice it serves. Order the work so each slice ends in a testable state.
4. **Specify red, green, and cleanup.** Describe the test to add and its expected failure before the behavior exists. Specify the smallest change to make it pass, then what can be cleaned up with tests still green. A harness, fixture, or syntax error isn't a valid red result. Where an automated red step isn't applicable, name the alternative check and why.
5. **Review before handing off.** Check that every criterion has a task and evidence. Call out any unresolved decisions and mark unrun commands as proposed. Use the repo's plan location, or return the plan in the response. Wait for authorization before implementing if asked only to plan.

## Task format

```text
Task: [observable outcome] | Depends on: [IDs or none]
Acceptance: [criterion ID] Given [state], when [action], then [result]
Files: [existing or proposed path::symbol, change and reason]
Red: [test case, command, expected failure]
Green: [minimal implementation, same command, expected pass]
Finish: [cleanup and relevant regression check]
```

## Attribution

Adapted from Jesse Vincent's [writing-plans](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans/SKILL.md) in [obra/superpowers](https://github.com/obra/superpowers), commit `522986dabe61efd8bee711a6ffe30df679cf6195`, under the [MIT License](LICENSE). Condensed the planning workflow and removed plugin, worktree, and commit requirements.
