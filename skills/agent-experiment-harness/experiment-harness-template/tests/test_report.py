from experiment_harness.example import MockArithmetic, direct, score, verify
from experiment_harness.providers import Price
from experiment_harness.report import write_report
from experiment_harness.runner import Allowance, Arm, Block, run


def test_report_separates_measures_and_writes_png(tmp_path):
    mock, price = MockArithmetic(), Price("1", "4")
    arms = [Arm("Direct", mock, "mock", price, direct), Arm("Verified", mock, "mock", price, verify)]
    blocks = [Block("task-1", "2 + 3", 5), Block("task-2", "5 + 1", 6)]
    path = tmp_path / "trials.jsonl"
    result = run(path, blocks, arms, score, Allowance(2, 8, 4, "0.000050"),
                 total_budget_usd="0.000110", seed=42, revision="test")
    assert result.stop == "projected_block_cap"

    report, plot = write_report(path, tmp_path)
    markdown = report.read_text()
    assert "Complete paired blocks: **1/2**" in markdown
    assert "## Accuracy" in markdown and "| Direct | 0/1 |" in markdown
    assert "## Cost" in markdown and "| Verified | 8 | 2 | 0.000016" in markdown
    assert "## Wall-clock time" in markdown
    assert "Verified − Direct | +100.0 | —" in markdown
    assert plot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
