"""Generate paired summaries and two empirical Pareto views."""

import random
from decimal import Decimal
from pathlib import Path
from statistics import mean, median, quantiles

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from .providers import usd
from .runner import read_checkpoint


def _label(value):
    return value.replace("|", r"\|").replace("\n", " ")


def _interval(deltas):
    rng = random.Random(42)
    samples = [mean(rng.choices(deltas, k=len(deltas))) for _ in range(2_000)]
    cuts = quantiles(samples, n=40, method="inclusive")
    return cuts[0], cuts[-1]


def _plot(summaries, path):
    figure = Figure(figsize=(9, 4), layout="constrained")
    FigureCanvasAgg(figure)
    for ax, (xlabel, metric) in zip(figure.subplots(1, 2), [
        ("Mean estimated USD per trial", "cost"),
        ("Median wall-clock seconds per trial", "seconds"),
    ]):
        points = [(float(s[metric]), s["accuracy"]) for s in summaries]
        frontier = []
        for x, y in sorted(set(points), key=lambda p: (p[0], -p[1])):
            if not frontier or y > frontier[-1][1]:
                frontier.append((x, y))
        if len(frontier) > 1:
            ax.step(*zip(*frontier), where="post", color="C0", alpha=0.5)
        for i, (summary, (x, y)) in enumerate(zip(summaries, points)):
            ax.scatter(x, y, label=summary["arm"], color=f"C{i % 10}", zorder=3)
        ax.set(xlabel=xlabel, ylabel="Accepted fraction", ylim=(-0.05, 1.05))
        if points:
            ax.legend()
        else:
            ax.text(0.5, 0.5, "No complete blocks", ha="center", transform=ax.transAxes)
    figure.savefig(path, dpi=150)


def write_report(checkpoint: Path, out_dir: Path) -> tuple[Path, Path]:
    manifest, rows, spent, pending = read_checkpoint(checkpoint)
    arms = manifest["arms"]
    complete = [block for block in manifest["blocks"] if all((block, arm) in rows for arm in arms)]
    n = len(complete)
    trial_cost = sum((usd(r["cost_usd"]) for r in rows.values()), Decimal(0))
    lines = [
        "# Experiment results", "",
        f"Complete paired blocks: **{n}/{len(manifest['blocks'])}**.",
        f"Excluded unpaired trial rows: **{len(rows) - n * len(arms)}**.",
        f"Total accounted USD (including excluded rows and reconciliations): **${spent:.6f}**.",
        f"Of that, reconciled interrupted attempts: **${spent - trial_cost:.6f}**.",
    ]
    if pending is not None:
        lines.append("**Warning:** an interrupted trial has not been reconciled; spend is incomplete.")
    if not n:
        lines.append("No complete blocks are available for comparisons.")

    accuracy = [
        "## Accuracy", "", "| Arm | Accepted / trials | Acceptance | Allowance exhausted |",
        "| --- | ---: | ---: | ---: |",
    ]
    cost = [
        "## Cost", "", "| Arm | Input tokens | Output tokens | Total estimated USD | Mean estimated USD / trial |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    wall = [
        "## Wall-clock time", "", "| Arm | Median seconds / trial | Total trial seconds |", "| --- | ---: | ---: |",
    ]
    contrasts = [
        "### Paired accuracy differences", "",
        "Paired percentile bootstrap (95%, 2,000 resamples of whole blocks, fixed seed). "
        "Use this interval only when blocks are independent; use a cluster bootstrap for correlated repeats.", "",
        "| Arm − baseline | Difference (pp) | 95% CI (pp) |", "| --- | ---: | ---: |",
    ]
    summaries = []
    baseline = arms[0]
    for arm in arms if n else []:
        trials = [rows[block, arm] for block in complete]
        accepted = sum(r["accepted"] for r in trials)
        exhausted = sum(r["outcome"] == "allowance_exhausted" for r in trials)
        total = sum(usd(r["cost_usd"]) for r in trials)
        input_tokens = sum(r["input_tokens"] for r in trials)
        output_tokens = sum(r["output_tokens"] for r in trials)
        seconds = [r["wall_seconds"] for r in trials]
        name = _label(arm)
        accuracy.append(f"| {name} | {accepted}/{n} | {accepted/n:.1%} | {exhausted} |")
        cost.append(f"| {name} | {input_tokens} | {output_tokens} | {total:.6f} | {total/n:.6f} |")
        wall.append(f"| {name} | {median(seconds):.4f} | {sum(seconds):.4f} |")
        summaries.append({"arm": arm, "accuracy": accepted/n, "cost": total/n, "seconds": median(seconds)})
        if arm != baseline:
            deltas = [rows[block, arm]["accepted"] - rows[block, baseline]["accepted"] for block in complete]
            ci = "—"
            if n > 1:
                low, high = _interval(deltas)
                ci = f"[{low*100:+.1f}, {high*100:+.1f}]"
            contrasts.append(f"| {name} − {_label(baseline)} | {mean(deltas)*100:+.1f} | {ci} |")

    out_dir.mkdir(parents=True, exist_ok=True)
    report, plot = out_dir / "report.md", out_dir / "pareto.png"
    report.write_text("\n".join(
        lines + [""] + accuracy + [""] + contrasts + [""] + cost + [""] + wall
        + ["", "![Accuracy vs. cost and time](pareto.png)", ""]
    ), encoding="utf-8")
    _plot(summaries, plot)
    return report, plot
