#!/usr/bin/env python3
"""Draw 30 random rows (random.Random(13)) whose verdict is `true` from each ledger of D5-s7.
Run from the export root: python3 $HOME/verify-D5-7/sample_ledgers.py
Writes sample_<ledger>.tsv beside this file and a context file under $HOME/work."""
import csv, random, sys
from pathlib import Path
csv.field_size_limit(10**9)
here = Path(__file__).parent
L = Path('tests/features.py').read_text().split('\n')
for led in ('LEDGER_M3.tsv', 'LEDGER_M4.tsv'):
    rows = list(csv.reader(open(f'dev/audit/rounds/round13/D5/s7/{led}'), delimiter='\t', quoting=csv.QUOTE_NONE))
    hdr = rows[0]
    vi = next(i for i, h in enumerate(hdr) if 'verdict' in h.lower())
    good = [r for r in rows[1:] if len(r) > vi and r[vi] == 'true']
    s = random.Random(13).sample(good, 30)
    print(led, 'header', hdr, 'rows', len(rows) - 1, 'true', len(good))
    for r in s[:2]: print('   ', r)
    with open(here / f'sample_{led}', 'w') as o:
        o.write('\n'.join('\t'.join(r) for r in [hdr] + s) + '\n')
