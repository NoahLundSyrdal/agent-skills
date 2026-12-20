import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import sys


METRICS = {"accuracy", "cost_usd", "wall_seconds"}


def number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
        raise ValueError(f"{name} must be a JSON number")
    n = Decimal(value)
    if not n.is_finite() or n < 0 or (positive and n == 0):
        raise ValueError(f"{name} must be finite and {'positive' if positive else 'nonnegative'}")
    return n


def label(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value


def block_key(row):
    repeat = row["repeat"]
    if type(repeat) is not int or repeat < 0:
        raise ValueError("repeat must be a nonnegative integer")
    return label(row["fixture"], "fixture"), repeat


def check(config_file, trials_file, prior):
    raw = config_file.read_bytes()
    protocol_id = hashlib.sha256(raw).hexdigest()
    spec = json.loads(raw, parse_float=Decimal)
    label(spec["run_id"], "run_id")
    label(spec["baseline"], "baseline")
    sources = spec["sota_sources"]
    if not isinstance(sources, list) or not sources:
        raise ValueError("include at least one SOTA source")
    for source in sources:
        label(source, "SOTA source")
    metrics = spec["report_metrics"]
    if not isinstance(metrics, list) or len(metrics) != len(METRICS) or set(metrics) != METRICS:
        raise ValueError("report accuracy, cost_usd, and wall_seconds separately; no combined score")
    limit = number(spec["study_usd_cap"], "study_usd_cap", positive=True)
    spent = number(prior, "prior spend/reservations")
    arms = spec["arms"]
    if not isinstance(arms, dict) or len(arms) < 2:
        raise ValueError("supply at least two arms")
    allowances = set()
    for arm, limits in arms.items():
        label(arm, "arm")
        if type(limits["token_cap"]) is not int:
            raise ValueError("token_cap must be an integer")
        allowances.add(tuple(number(limits[k], k, positive=True)
                             for k in ("usd_cap", "token_cap", "wall_seconds")))
    if len(allowances) != 1:
        raise ValueError("all arms must have equal USD, token, and wall-time allowances")
    usd_cap, _, _ = allowances.pop()
    if not isinstance(spec["blocks"], list):
        raise ValueError("blocks must be a list")
    blocks = [block_key(block) for block in spec["blocks"]]
    if not blocks or len(set(blocks)) != len(blocks):
        raise ValueError("blocks must be nonempty and unique")
    known = set(blocks)

    attempts = {}
    overspent = []
    try:
        stream = trials_file.open(encoding="utf-8")
    except FileNotFoundError:
        stream = None
    if stream is not None:
        with stream:
            for line_no, line in enumerate(stream, 1):
                try:
                    row = json.loads(line, parse_float=Decimal)
                    if row["protocol_id"] != protocol_id:
                        raise ValueError("checkpoint belongs to a different frozen protocol")
                    block = block_key(row)
                    arm = label(row["arm"], "arm")
                    key = (*block, arm)
                    if block not in known or arm not in arms or key in attempts:
                        raise ValueError(f"unknown or duplicate attempt: {key!r}")
                    status = row["status"]
                    if status == "completed":
                        if number(row["accuracy"], "accuracy") > 1:
                            raise ValueError("accuracy must be in [0, 1]")
                    elif status != "failed" or row["accuracy"] is not None:
                        raise ValueError("failed attempts must have null accuracy")
                    number(row["wall_seconds"], "wall_seconds")
                    cost = number(row["cost_usd"], "cost_usd")
                    spent += cost
                    if cost > usd_cap:
                        overspent.append({"fixture": block[0], "repeat": block[1], "arm": arm})
                    attempts[key] = status
                except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                    raise ValueError(f"{trials_file}:{line_no}: {exc}") from exc

    paired = partial = failed_terminal = 0
    next_block = None
    reserve = Decimal(0)
    for fixture, repeat in blocks:
        pending = [arm for arm in arms if (fixture, repeat, arm) not in attempts]
        if not pending:
            if all(attempts[fixture, repeat, arm] == "completed" for arm in arms):
                paired += 1
            else:
                failed_terminal += 1
            continue
        partial += int(len(pending) < len(arms))
        if next_block is None:
            reserve = usd_cap * len(pending)
            next_block = {"fixture": fixture, "repeat": repeat, "pending_arms": pending}
    blocked = bool(overspent) or spent + reserve > limit
    return {
        "status": "budget_blocked" if blocked else "ready" if next_block else "finished",
        "protocol_id": protocol_id,
        "terminal_attempts": len(attempts),
        "failed_attempts": sum(status == "failed" for status in attempts.values()),
        "planned_blocks": len(blocks),
        "complete_pairs": paired,
        "partial_blocks": partial,
        "failed_terminal_blocks": failed_terminal,
        "next_block": next_block,
        "next_block_reserve_usd": str(reserve),
        "committed_usd": str(spent),
        "study_usd_cap": str(limit),
        "arm_cost_overruns": overspent,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate a frozen evaluation and plan its next block.")
    parser.add_argument("protocol", type=Path)
    parser.add_argument("trials", type=Path)
    parser.add_argument("--prior-usd", default="0", type=Decimal)
    args = parser.parse_args()
    try:
        report = check(args.protocol, args.trials, args.prior_usd)
    except (KeyError, TypeError, ValueError, OSError, InvalidOperation) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(report["status"] == "budget_blocked")


if __name__ == "__main__":
    sys.exit(main())
