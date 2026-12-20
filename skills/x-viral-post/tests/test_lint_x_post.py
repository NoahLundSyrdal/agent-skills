from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "lint_x_post.py"


def run(draft, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        input=draft,
        capture_output=True,
        text=True,
    )


def test_checks_each_post_and_accepts_exact_limit():
    result = run("a" * 280 + "\n \t---\t\n" + "b" * 281)
    assert result.returncode == 1
    assert "Post #1: 280/280" in result.stdout
    assert "Post #2: 281/280" in result.stdout
    assert "ERROR: post #2 exceeds 280 by 1" in result.stdout


@pytest.mark.parametrize("url", [
    "https://example.org",
    "https://example.org/" + "x" * 300,
    "github.com/example/project",
])
def test_counts_urls_as_23_and_suggests_reply_for_external_opening_link(url):
    result = run("a" * 253 + f" ({url}).")
    assert result.returncode == 0
    assert "Post #1: 280/280" in result.stdout
    assert "post #1 has an external link; consider moving it to a reply" in result.stdout


def test_ignores_x_links_and_links_in_replies():
    result = run("Repro: https://x.com/user/status/1\n---\nCode: https://github.com/user/repo")
    assert result.returncode == 0
    assert "external link" not in result.stdout
    assert "Post #1: 30/280" in result.stdout


def test_x_host_substring_does_not_exempt_external_domain():
    result = run("https://x.com.example.org/repo")
    assert "external link" in result.stdout


def test_technical_filenames_are_not_bare_urls():
    result = run("Run parser.py and install.sh from the repo.")
    assert "Post #1: 43/280" in result.stdout
    assert "external link" not in result.stdout


def test_unicode_nfc_and_weighted_emoji_and_cjk():
    result = run("e\u0301漢👩🏽‍💻🇳🇴1️⃣")
    assert result.returncode == 0
    assert "Post #1: 9/280" in result.stdout
    assert run("漢" * 141).returncode == 1


@pytest.mark.parametrize("line, diagnostic", [
    ("Here's a thread 🧵", "generic opener"),
    ("1/3 🧵 Here’s a thread about SQLite", "generic opener"),
    ("Unpopular opinion: use sed.", "generic opener"),
    ("I'm excited to announce the new release", "generic opener"),
    ("What a Game‑changer!", "hype phrase"),
])
def test_flags_stock_language_in_every_post_without_making_it_an_error(line, diagnostic):
    result = run(f"We cut CI setup from 18 s to 3 s.\n---\n{line}")
    assert result.returncode == 0
    assert f"WARN: post #2 {diagnostic}" in result.stdout


def test_hook_scores_first_line_for_brevity_specificity_and_result():
    sharp = run("We cut SQLite startup from 500 ms to 40 ms.\n" + "Notes " * 20)
    vague = run("Unpopular opinion: this is the future.\nWe cut SQLite startup from 500 ms to 40 ms.")
    assert "Hook: 4/4" in sharp.stdout
    assert "Hook: 1/4" in vague.stdout
    assert "- 1–90 weighted chars" in run("a" * 91).stdout


@pytest.mark.parametrize("draft, index", [("", 1), ("\n---\ntext", 1), ("text\n---", 2)])
def test_rejects_empty_posts(draft, index):
    result = run(draft)
    assert result.returncode == 1
    assert f"ERROR: post #{index} is empty" in result.stdout


def test_file_input_and_usage_error(tmp_path):
    path = tmp_path / "draft.txt"
    path.write_bytes("Perf: 3× faster\r\n---\r\nRepro steps".encode())
    result = run("", path)
    assert result.returncode == 0
    assert "Post #2: 11/280" in result.stdout
    result = run("", tmp_path / "missing.txt")
    assert result.returncode == 2
    assert "error:" in result.stderr
