import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


def git(repo, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, check=check
    )


def paths(data):
    return [os.fsdecode(part) for part in data.split(b"\0") if part]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


DIFF = ("diff", "--no-ext-diff", "--no-textconv", "--no-renames")
UNTRACKED = ("ls-files", "--others", "--exclude-standard", "-z")


def snapshot(repo):
    head = git(repo, "rev-parse", "--verify", "HEAD").stdout.decode().strip()
    index = git(repo, "ls-files", "--stage", "-z").stdout
    working = git(repo, *DIFF, "--binary", "--full-index").stdout
    untracked = []
    for name in paths(git(repo, *UNTRACKED).stdout):
        path = repo / name
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            content = digest(os.fsencode(os.readlink(path)))
        elif stat.S_ISREG(mode):
            content = file_digest(path)
        else:
            raise ValueError(f"unsupported untracked artifact: {name!r}")
        untracked.append((name, mode, content))
    return digest(json.dumps([head, digest(index), digest(working), untracked]).encode())


def record(repo, receipt, argv):
    if argv[:1] == ["--"]:
        argv = argv[1:]
    if not argv:
        raise ValueError("supply the command after --")
    log = receipt.with_suffix(".log")
    if log == receipt or log.exists() or receipt.exists():
        raise ValueError("choose new receipt and log paths")
    before = snapshot(repo)
    with log.open("xb") as output:
        result = subprocess.run(argv, cwd=repo, stdout=output, stderr=subprocess.STDOUT)
    after = snapshot(repo)
    data = dict(argv=argv, exit_code=result.returncode, snapshot=before,
                unchanged=(before == after), log_sha256=file_digest(log))
    with receipt.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"receipt": str(receipt), "log": str(log), **data}))
    return int(result.returncode != 0 or before != after)


def verify(repo, base, manifest, allow_no_changes):
    base = git(repo, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").stdout.decode().strip()
    current = snapshot(repo)
    report = {
        "snapshot": current,
        "changed_since_base": paths(git(repo, *DIFF, "--name-only", "-z", base, "--").stdout),
        "staged": paths(git(repo, *DIFF, "--cached", "--name-only", "-z").stdout),
        "unstaged": paths(git(repo, *DIFF, "--name-only", "-z").stdout),
        "untracked": paths(git(repo, *UNTRACKED).stdout),
        "tests": {},
        "criteria": {},
        "problems": [],
    }
    problems = report["problems"]
    if not allow_no_changes and not any(report[key] for key in
                                        ("changed_since_base", "staged", "unstaged", "untracked")):
        problems.append("no changes found")
    for label, args in (("working diff", (base, "--")), ("index diff", ("--cached", base, "--"))):
        check = git(repo, *DIFF, "--check", *args, check=False)
        if check.returncode:
            problems.append(f"{label}: {os.fsdecode(check.stdout + check.stderr).strip()}")

    spec = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or not isinstance(spec.get("required_tests"), list):
        raise ValueError("manifest must specify required_tests as a list")
    if not isinstance(spec.get("criteria"), list) or not spec["criteria"]:
        raise ValueError("manifest must specify a nonempty criteria list")
    for item in spec["required_tests"]:
        argv = item["argv"]
        if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv):
            raise ValueError("required test argv must be a nonempty array of strings")
        name = item["receipt"]
        if name in report["tests"]:
            raise ValueError(f"duplicate receipt: {name!r}")
        receipt = manifest.parent / name
        try:
            data = json.loads(receipt.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("argv") != argv:
                reason = "command mismatch"
            elif type(data.get("exit_code")) is not int or data["exit_code"] != 0:
                reason = "test did not exit successfully"
            elif data.get("unchanged") is not True or data.get("snapshot") != current:
                reason = "stale receipt or test changed the snapshot"
            elif data.get("log_sha256") != file_digest(receipt.with_suffix(".log")):
                reason = "log digest mismatch"
            else:
                reason = "pass"
        except (OSError, ValueError) as exc:
            reason = f"unreadable receipt or log: {exc}"
        report["tests"][name] = reason
        if reason != "pass":
            problems.append(f"{name}: {reason}")

    for item in spec["criteria"]:
        key = item["id"]
        if not isinstance(key, str) or not key.strip() or key in report["criteria"]:
            raise ValueError("criterion IDs must be nonempty and unique")
        path = manifest.parent / item["artifact"]
        present = path.is_file() and path.stat().st_size > 0
        report["criteria"][key] = {"artifact": str(path), "present": present}
        if not present:
            problems.append(f"{key}: missing or empty artifact")
    if snapshot(repo) != current:
        problems.append("snapshot changed during verification")
    print(json.dumps(report, indent=2))
    return int(bool(problems))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    commands = parser.add_subparsers(dest="action", required=True)
    capture = commands.add_parser("record")
    capture.add_argument("--receipt", type=Path, required=True)
    capture.add_argument("argv", nargs=argparse.REMAINDER)
    gate = commands.add_parser("verify")
    gate.add_argument("--base", required=True)
    gate.add_argument("--manifest", required=True, type=Path)
    gate.add_argument("--allow-no-changes", action="store_true")
    args = parser.parse_args()
    try:
        repo = Path(os.fsdecode(git(args.repo, "rev-parse", "--show-toplevel").stdout).rstrip("\n"))
        if args.action == "record":
            return record(repo, args.receipt, args.argv)
        return verify(repo, args.base, args.manifest, args.allow_no_changes)
    except subprocess.CalledProcessError as exc:
        print(f"Git error: {os.fsdecode(exc.stderr).strip()}", file=sys.stderr)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
