import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_artifacts.py"
COMMAND = [sys.executable, "-c", "print('independent test output')"]


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


@pytest.fixture
def target(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "app.py").write_text("value = 1\n")
    git(repo, "add", "app.py")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "baseline")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "required_tests": [{"argv": COMMAND, "receipt": "test.json"}],
        "criteria": [{"id": "R1", "artifact": "test.log"}],
    }))
    return repo, git(repo, "rev-parse", "HEAD"), manifest


def run(repo, *args):
    result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo), *map(str, args)],
                            capture_output=True, text=True)
    return result.returncode, json.loads(result.stdout)


def capture(repo, manifest, command=COMMAND):
    return run(repo, "record", "--receipt", manifest.with_name("test.json"), "--", *command)


def verify(repo, base, manifest, *options):
    return run(repo, "verify", "--base", base, "--manifest", manifest, *options)


def test_pass_records_staged_unstaged_and_untracked(target):
    repo, base, manifest = target
    app = repo / "app.py"
    app.write_text("value = 2\n")
    git(repo, "add", "app.py")
    app.write_text("value = 3\n")
    (repo / "witness.txt").write_text("first\n")
    assert capture(repo, manifest)[0] == 0
    status, report = verify(repo, base, manifest)
    assert status == 0
    assert report["staged"] == report["unstaged"] == ["app.py"]
    assert report["untracked"] == ["witness.txt"]
    assert report["tests"] == {"test.json": "pass"}
    assert report["criteria"]["R1"]["present"]
    (repo / "witness.txt").write_text("other\n")
    status, report = verify(repo, base, manifest)
    assert status == 1
    assert "stale receipt" in report["tests"]["test.json"]


def test_missing_receipt_and_artifact_and_no_changes(target):
    status, report = verify(*target)
    assert status == 1
    assert "no changes found" in report["problems"]
    assert not report["criteria"]["R1"]["present"]
    assert "unreadable" in report["tests"]["test.json"]


def test_no_change_exception_does_not_skip_evidence(target):
    repo, base, manifest = target
    assert capture(repo, manifest)[0] == 0
    assert verify(repo, base, manifest, "--allow-no-changes")[0] == 0
    manifest.with_name("test.log").write_text("forged output\n")
    status, report = verify(repo, base, manifest, "--allow-no-changes")
    assert status == 1
    assert report["tests"]["test.json"] == "log digest mismatch"


def test_failed_command_does_not_pass(target):
    repo, base, manifest = target
    failure = [sys.executable, "-c", "print('failure'); raise SystemExit(9)"]
    spec = json.loads(manifest.read_text())
    spec["required_tests"][0]["argv"] = failure
    manifest.write_text(json.dumps(spec))
    assert capture(repo, manifest, failure)[0] == 1
    status, report = verify(repo, base, manifest, "--allow-no-changes")
    assert status == 1
    assert report["tests"]["test.json"] == "test did not exit successfully"


def test_test_changed_workspace_and_diff_check(target):
    repo, base, manifest = target
    command = [sys.executable, "-c", "open('app.py','w').write('value = 2  \\n')"]
    spec = json.loads(manifest.read_text())
    spec["required_tests"][0]["argv"] = command
    manifest.write_text(json.dumps(spec))
    status, receipt = capture(repo, manifest, command)
    assert status == 1
    assert not receipt["unchanged"]
    status, report = verify(repo, base, manifest)
    assert status == 1
    assert any("trailing whitespace" in item for item in report["problems"])
