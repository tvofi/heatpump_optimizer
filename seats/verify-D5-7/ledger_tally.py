#!/usr/bin/env python3
"""Verdict counts of the finder's ledgers, and the verdict on units name_sweep.py shows naming dead symbols.
Run from the export root: python3 $HOME/verify-D5-7/ledger_tally.py"""
import csv, collections
csv.field_size_limit(10**9)
D = 'dev/audit/rounds/round13/D5/s7/'
LINES = ('2109', '2240', '14525', '29551', '56543', '88259', '96523', '16820', '7203')
for m in ('M3', 'M4'):
    R = list(csv.DictReader(open(D + f'LEDGER_{m}.tsv'), delimiter='\t', quoting=csv.QUOTE_NONE))
    print(m, dict(collections.Counter(r['verdict'] for r in R)))
    for r in R:
        if m == 'M4' and r['line'] in LINES: print(r['line'], r['result'], '|', r['verdict'], '|', r['truth'])
