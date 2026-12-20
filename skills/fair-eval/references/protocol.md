# Protocol contract

The offline helper needs Python 3.10+. Freeze a JSON config before the first checkpoint; retain the same file and checkpoint when resuming. This example starts with no JSONL file.

```json
{
  "run_id": "agent-layout-v1",
  "sota_sources": ["https://www.swebench.com/"],
  "baseline": "single agent with the same tools and base model",
  "arms": {
    "solo": {"usd_cap": 2, "token_cap": 25000, "wall_seconds": 300},
    "parallel": {"usd_cap": 2, "token_cap": 25000, "wall_seconds": 300}
  },
  "study_usd_cap": 15,
  "report_metrics": ["accuracy", "cost_usd", "wall_seconds"],
  "blocks": [
    {"fixture": "repo-a@8f29f6d", "repeat": 0},
    {"fixture": "repo-b@5bae49f", "repeat": 0}
  ]
}
```

Budget figures are USD. Run preflight with any already-charged spend outside this checkpoint (e.g. pilots) included once, and reserve any additional unsettled external charges. Replace `SKILL` with this skill's directory.

```sh
python3 "$SKILL/scripts/check_eval_protocol.py" protocol.json trials.jsonl --prior-usd 1.50
```

Each line of `trials.jsonl` is one terminal attempt, written by your runner (not this helper). Copy the returned `protocol_id` into each row. Example schema:

```json
{"protocol_id":"<returned ID>","fixture":"repo-a@8f29f6d","repeat":0,"arm":"solo","status":"completed","accuracy":1,"cost_usd":0.74,"wall_seconds":19}
{"protocol_id":"<returned ID>","fixture":"repo-a@8f29f6d","repeat":0,"arm":"parallel","status":"failed","accuracy":null,"cost_usd":0.51,"wall_seconds":26}
```

The helper checks caps and identities, accounts for terminal attempts including failures, distinguishes fully measured pairs from partial blocks and failed terminal blocks, and returns the next block's pending arms and worst-case reservation. A failed attempt is terminal, not an invitation to rerun under the same identity. Exit 0: `ready` or `finished`; exit 1: `budget_blocked`; exit 2: invalid config/checkpoint. Archive pending receipts and reconcile them separately before trusting readiness. The validator cannot verify that SOTA sources were read, that results are accurate, or that caps are enforced in the provider.
