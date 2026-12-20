---
name: pr-arch-guard
description: Review a PR's structural diff for new layer violations, dependency cycles, and public API blast radius before reading line by line.
---

# PR Architecture Guard

Use on a PR or a change set that moves code across boundaries. Decide whether the shape is safe before discussing naming or style.

1. **Pin both revisions.** Compare the PR head to its merge base with the intended target. List changed files, including deletes, moves, manifests, schemas, entrypoints, and re-exports. Read the repo's architecture docs and rules; infer a rule only if the repository supports it, and label it inferred.
2. **Diff relationships, not just files.** Map added and removed dependency edges. Apply directional layer rules to new edges, then trace short paths that close a cycle. Show a concrete source location for the new edge. A pre-existing cycle is context; an enlarged or newly joined component is a regression. Prefer the repo's native graph tool when it understands more of the build than the fallback.
3. **Trace public blast radius.** Identify changes to signatures, exports, wire/schema contracts, behavior, and compatibility guarantees. Follow reverse references through re-export hubs and workspace/package boundaries. Name direct consumers, representative transitive entrypoints, and external consumers you cannot enumerate. Compare old and new contract and require a relevant compatibility test, migration, or deliberate versioning decision. An unchanged import graph does not prove a stable API.
4. **Verify what the graph cannot.** Check framework wiring, generated code, aliases, dependency injection, config-only routing, and runtime dispatch with native tooling or source, as needed. A static edge is not runtime reachability. Cite observed evidence and mark unresolved routes rather than writing “no impact.”
5. **Report structural findings first.** Use `severity | new edge or contract | affected entrypoints | evidence | smallest repair`. Separate proven issues, pre-existing debt, and unknowns. Then review the patch line by line; do not bury a boundary violation below nits.

Use [arch_diff.py](scripts/arch_diff.py) for a read-only, lightweight Git comparison and consult its [coverage notes](references/graph.md). Never replace the package's own API/compiler checks with the fallback.

## Before vs After

**Before:** “Looks good; consider renaming `getInvoice`.” The UI now imports storage directly and storage already imports a UI-owned type.

**After:** “Block: `ui/invoice.ts:4 → db/invoice.ts → ui/invoice.ts` is a new cycle and bypasses the service boundary. Route through the invoice service; move the shared type to the contract layer. The changed response type is re-exported from the public index, so also verify the report job and the downstream SDK before approval.”

## Research basis

[Blueprint guardrails](https://github.com/NoahLundSyrdal/blueprint_plugin/blob/389666dd4deb2aae7c59c062902d6ed47cde3a51/src/blueprint/guardrails.py) match directed, typed edges against policy and default to added edges; its [impact service](https://github.com/NoahLundSyrdal/blueprint_plugin/blob/389666dd4deb2aae7c59c062902d6ed47cde3a51/src/blueprint/service.py) reports upstream/downstream neighbors and affected entrypoints. Its [architecture notes](https://github.com/NoahLundSyrdal/blueprint_plugin/blob/389666dd4deb2aae7c59c062902d6ed47cde3a51/docs/architecture.md) distinguish source relationships from runtime execution. This fallback deliberately makes fewer claims than Blueprint.
