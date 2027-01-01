#!/usr/bin/env python3
"""Run from the repository root: python3 probe_once.py <ref>.
Counts the severity definitions standing under dev/governance at <ref>, and the
other carried lines. Exit 0 only when one definition stands and all are present."""
import subprocess, sys
ref = sys.argv[1]
def show(p): return subprocess.check_output(['git', 'show', f'{ref}:dev/governance/{p}'], text=True)
def flat(s): return ' '.join(s.split())
files = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', ref, 'dev/governance'], text=True).split()
old = ('wrong money or wrong comfort', '`critical` — a merge to `main`', 'a measured cost exceeds what the mechanism')
texts = {f: flat(subprocess.check_output(['git', 'show', f'{ref}:{f}'], text=True)) for f in files if f.endswith('.md')}
stale = [(f, m) for f, t in texts.items() for m in old if m in t]
new = [f for f, t in texts.items() if '*Reach*: **wide**' in t]
carried = {'roles/verifier.md': 'do effect and reach', 'roles/judge.md': 'Set effect and reach by',
           'dimensions/D14.md': 'at most 10 medium', 'dimensions/D1.md': 'Level, uncrossed',
           'dimensions/D2.md': 'Level, uncrossed', 'dimensions/D4.md': 'Level, uncrossed',
           'dimensions/D12.md': 'Level, uncrossed', 'dimensions/D16.md': 'Levels, uncrossed'}
missing = [p for p, m in carried.items() if m not in flat(show(p))]
print(f'RESULT definitions={len(new)} stale_texts={len(stale)} carried_missing={len(missing)}')
sys.exit(0 if len(new) == 1 and not stale and not missing else 1)
