# Fallback dependency scan

Requires Python 3.10+ and Git. Replace `SKILL` with this skill's directory. Review immutable commits; for uncommitted changes use the repo-native checker or inspect the working diff separately.

```sh
base=$(git merge-base origin/main HEAD)
python3 "$SKILL/scripts/arch_diff.py" --repo . --base "$base" --head HEAD \
  --forbid 'web/ui/*:web/db/*' --forbid 'src/ui/*:src/db/*'
```

`--forbid SOURCE:DESTINATION` can be repeated; patterns are case-sensitive Python shell globs matching repo-relative POSIX paths (`*` can cross directories). The output includes new/removed edges and their source lines, new or expanded cycles with witness paths, and transitive **static importers** of changed source files from both revisions. Use the impact list to check public exports and compatibility manually; it does not identify a breaking API change. Exit 0 means no detected cycle or rule regression, 1 means a detected regression, 2 means invalid input or a failed scan.

- **Python:** AST imports, including relative imports; local packages/modules and conventional `src/` or explicit repeatable `--python-root` roots. Package initializer side effects, arbitrary sys.path changes, and dynamic imports are not traced.
- **TypeScript:** static relative imports and re-exports, relative index files, and common emitted-extension-to-source mapping. No tsconfig paths, workspace package aliases, compiler analysis, dynamic imports or CommonJS.
- **Rust:** conventional crate roots (`src/lib.rs`, `src/main.rs`, or their workspace equivalents), static `use` paths and external `mod name;` declarations. Check Cargo config, feature gates, grouped nested imports, inline module scope, macro expansion and custom module paths using the project's native tools. Module declarations are structural edges, not proof of runtime calls.
- A parse error or ambiguous resolved candidate is reported when detected. Unresolved edges are not a certificate of absence. Use `cargo`/TypeScript/Python project checks as appropriate; the helper does not execute project code or install dependencies.
