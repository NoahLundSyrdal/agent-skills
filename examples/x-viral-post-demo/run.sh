#!/usr/bin/env bash
# Reproduce the before/after demo: same fixture, same prompt, same model and
# settings; the only difference is whether x-viral-post is installed.
# Needs: Node.js 22.20+, Codex CLI, Python 3.8+, and Ollama with the model
# pulled (`ollama pull gpt-oss:20b`, 13 GB) and served with
# OLLAMA_CONTEXT_LENGTH=32768 (the 4096 default is too small for the agent
# prompt). No API key or account is needed.
# To use a hosted model instead: CODEX_ARGS="--model <name>" after `codex login`.
# Usage: examples/x-viral-post-demo/run.sh [output-dir]   (default: a temp dir)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
OUT="${1:-$(mktemp -d)}"
CODEX_ARGS="${CODEX_ARGS:---oss --local-provider ollama --model gpt-oss:20b}"
SOURCE="${SKILL_SOURCE:-NoahLundSyrdal/agent-skills}"

for arm in baseline with-skill; do
  work="$OUT/$arm"
  mkdir -p "$work"
  cp -R "$HERE/fixture" "$work/fixture"
  git -C "$work" init -q
  if [ "$arm" = with-skill ]; then
    (cd "$work" && npx -y skills add "$SOURCE" --skill x-viral-post -a codex -y >/dev/null)
  fi
  (cd "$work" && codex exec $CODEX_ARGS --sandbox workspace-write \
      --skip-git-repo-check -o final-message.txt - <"$HERE/prompt.txt" >codex.log 2>&1) \
      || echo "codex exit $?" >>"$work/codex.log"
  if [ ! -f "$work/post.txt" ]; then
    echo "== $arm"; echo "no post.txt written" | tee "$work/lint.txt"; continue
  fi
  python3 "$REPO/skills/x-viral-post/scripts/lint_x_post.py" "$work/post.txt" \
      >"$work/lint.txt" 2>&1 || echo "lint exit $?" >>"$work/lint.txt"
  echo "== $arm"; cat "$work/post.txt"; echo; cat "$work/lint.txt"
done
echo "Outputs in $OUT"
