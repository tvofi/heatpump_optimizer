#!/bin/bash
# C5: counts prose sentences over 40 words (whitespace tokens) in the four docs, sentences split by
# tools/audit/text_ledger.py's own unit rule; table rows and fenced code are excluded. Prints per-file counts.
# RESULT long_sentences=<total>
ROOT=${1:-.}
cd "$ROOT" && python3 -I - <<'PY'
import sys
sys.path.insert(0, 'tools/audit')
import text_ledger as T
total = 0
for f in ['docs/configuration.md', 'docs/how-it-works.md', 'docs/heat-curve.md', 'docs/architecture.md']:
    n = 0
    for line, kind, t in T.prose_units(open(f).read()):
        t = ' '.join(t.split())
        if kind != 'sentence' or t.startswith('|'):
            continue
        if len(t.split()) > 40:
            n += 1
    print(f, n)
    total += n
print(f'RESULT long_sentences={total}')
PY
