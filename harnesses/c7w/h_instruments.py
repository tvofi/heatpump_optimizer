#!/usr/bin/env python3
"""D6 c7: each INSTRUMENTS.md entry's instrument at the directory its section (or its own annotation) names."""
import os, re, sys
sec, mis, n = None, [], 0
null = '--null' in sys.argv  # only entries carrying their own (dir/) annotation
for i, l in enumerate(open('tools/audit/seat/INSTRUMENTS.md'), 1):
    if l.startswith('## '): sec = l[3:].strip(); continue
    m = re.match(r'- \[`([^`]+)`( \(([^)]+)\))?[^\]]*\]\(([^)]+)\)', l)
    if not m: continue
    name, _, d, link = m.groups()
    if null and not d: continue
    n += 1
    base = name.split()[0]
    loc = os.path.join(d or sec, base)
    named = re.search(r'`((?:tools|tests)/[^`]*/' + re.escape(base) + r')`', l)  # a path the entry states itself
    if named: loc = named.group(1)
    if not os.path.exists(loc): mis.append(f'line {i}: {loc} absent')
if not null:
    t = open('tools/audit/seat/INSTRUMENTS.md').read()
    if re.search(r'hpo_exec\.sh.*pinning Python 3\.14', t) and '3.14' not in open('tools/audit/seat/hpo_exec.sh').read():
        mis.append('hpo_exec.sh pins no Python 3.14')
for x in mis: print('  ', x)
print(f'entries={n} MISMATCH={len(mis)}')
