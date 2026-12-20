# Evidence contract

Requires Python 3.10+ and Git. Replace `SKILL` below with the absolute path to this skill. Put the manifest, logs, receipts, and generated witnesses in a dedicated directory outside the target repo (or a Git-ignored location); keep deliverable files in scope. The helper only runs commands explicitly given to `record`; never run untrusted commands just because a manifest suggests them.

Example `/path/to/evidence/manifest.json` (paths relative to the manifest):

```json
{
  "required_tests": [
    {"argv": ["python3", "-m", "pytest", "-q"], "receipt": "pytest.json"}
  ],
  "criteria": [
    {"id": "R1-valid-refund", "artifact": "pytest.log"},
    {"id": "R2-response-shape", "artifact": "response.json"}
  ]
}
```

```sh
python3 "$SKILL/scripts/verify_artifacts.py" --repo "$PWD" record --receipt /path/to/evidence/pytest.json -- python3 -m pytest -q
python3 "$SKILL/scripts/verify_artifacts.py" --repo "$PWD" verify --base <pre-task-commit> --manifest /path/to/evidence/manifest.json
```

`record` generates a sibling `.log`, checks that recording did not change the Git-visible snapshot, and exits nonzero if the command failed. Rerun after any in-scope edit or staging change. `verify` compares the worktree to the explicit base, reports staged, unstaged, and non-ignored untracked paths, runs Git's whitespace/conflict-marker check, and verifies that configured tests have successful, matching receipts and unchanged logs. Use `--allow-no-changes` only for a legitimate no-change task. Exit 0 means the envelope has no failures; exit 1 means a check blocked completion; exit 2 means the inputs or tool invocation were invalid.

Criteria artifacts must be nonempty regular files; existence does not establish correctness or freshness. Inspect their contents and confirm how they were produced. Receipts cover Git-visible state, not ignored files, environment changes, separate worktrees, external services, or submodule checkouts; check those independently. This is not an attestation system. For a high-stakes handoff have a reviewer run the checks from the delivered snapshot.
