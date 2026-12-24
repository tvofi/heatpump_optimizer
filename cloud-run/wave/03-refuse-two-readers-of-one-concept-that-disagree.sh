set -euo pipefail
if ! git cat-file -e "$PINNED:tools/policy/agreement.mjs" 2>/dev/null && ! git cat-file -e "$PINNED:.claude/workflows/agreement.mjs" 2>/dev/null; then
  echo "agreement lane: the base does not carry it, so its readers were restored from a base that predates it; skipped"
else
  if test -f .claude/workflows/agreement_py.py; then python3 -I .claude/workflows/agreement_py.py --out "$RUNNER_TEMP/agreement.json"; else python3 -I tools/policy/agreement_py.py --out "$RUNNER_TEMP/agreement.json"; fi
  if test -f .claude/workflows/agreement.mjs; then node .claude/workflows/agreement.mjs --py-json "$RUNNER_TEMP/agreement.json"; else node tools/policy/agreement.mjs --py-json "$RUNNER_TEMP/agreement.json"; fi
fi
