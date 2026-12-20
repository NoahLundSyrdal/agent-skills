import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_eval_protocol.py"


@pytest.fixture
def study(tmp_path):
    config = tmp_path / "config.json"
    trials = tmp_path / "trials.jsonl"
    config.write_text(json.dumps({
        "run_id": "demo",
        "sota_sources": ["https://www.swebench.com/"],
        "baseline": "solo",
        "arms": {arm: {"usd_cap": 2, "token_cap": 100, "wall_seconds": 50}
                 for arm in ("solo", "team")},
        "study_usd_cap": 5,
        "report_metrics": ["accuracy", "cost_usd", "wall_seconds"],
        "blocks": [{"fixture": f, "repeat": 0} for f in ("a", "b")],
    }))
    return config, trials


def run(study, *args):
    result = subprocess.run([sys.executable, str(SCRIPT), *map(str, study), *args],
                            capture_output=True, text=True)
    return result.returncode, json.loads(result.stdout) if result.stdout else result.stderr


def write(trials, protocol_id, fixture, arm, cost, status="completed"):
    row = dict(protocol_id=protocol_id, fixture=fixture, repeat=0, arm=arm,
               cost_usd=cost, wall_seconds=4, status=status,
               accuracy=1 if status == "completed" else None)
    with trials.open("a") as stream:
        stream.write(json.dumps(row) + "\n")


def test_budget_guard_uses_entire_next_block(study):
    status, report = run(study, "--prior-usd", "1.01")
    assert status == 1
    assert report["status"] == "budget_blocked"
    assert report["next_block_reserve_usd"] == "4"
    assert run(study, "--prior-usd", "1")[0] == 0


def test_resume_skips_terminal_rows_and_keeps_unequal_spend(study):
    protocol_id = run(study)[1]["protocol_id"]
    write(study[1], protocol_id, "a", "solo", 0.1)
    status, report = run(study)
    assert status == 0
    assert report["partial_blocks"] == 1
    assert report["next_block"]["pending_arms"] == ["team"]
    assert report["next_block_reserve_usd"] == "2"
    write(study[1], protocol_id, "a", "team", 0.7)
    write(study[1], protocol_id, "b", "solo", 0.3, "failed")
    write(study[1], protocol_id, "b", "team", 0.9)
    status, report = run(study)
    assert status == 0
    assert report["status"] == "finished"
    assert report["complete_pairs"] == report["failed_terminal_blocks"] == 1
    assert report["committed_usd"] == "2.0"
    assert report["failed_attempts"] == 1


@pytest.mark.parametrize("problem", ["unequal", "combined", "duplicate", "changed", "malformed", "overrun"])
def test_rejects_invalid_or_overbudget_protocol(study, problem):
    config, trials = study
    protocol_id = run(study)[1]["protocol_id"]
    spec = json.loads(config.read_text())
    expected_status = 2
    if problem == "unequal":
        spec["arms"]["team"]["token_cap"] = 200
        expected = "equal USD"
    elif problem == "combined":
        spec["report_metrics"].append("combined")
        expected = "no combined score"
    elif problem == "duplicate":
        write(trials, protocol_id, "a", "solo", 0.1)
        write(trials, protocol_id, "a", "solo", 0.1)
        expected = "duplicate attempt"
    elif problem == "changed":
        write(trials, protocol_id, "a", "solo", 0.1)
        spec["baseline"] = "different baseline"
        expected = "different frozen protocol"
    elif problem == "malformed":
        trials.write_text('{"partial":')
        expected = "trials.jsonl:1:"
    else:
        write(trials, protocol_id, "a", "solo", 2.1)
        expected_status, expected = 1, "budget_blocked"
    config.write_text(json.dumps(spec))
    status, report = run(study)
    assert status == expected_status
    assert expected in (report if isinstance(report, str) else report["status"])
