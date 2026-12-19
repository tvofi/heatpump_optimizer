#!/usr/bin/env python3
"""D6 c7: sweep_template.md's placeholder table and step (1) against sweep_render.py, replan.py and sweep_gantt.py."""
import re, sys
sys.path.insert(0, 'tools/audit/seat'); sys.path.insert(0, 'tools/plan')
import sweep_render as s
t = open('tools/audit/seat/sweep_template.md').read()
rows = {m.group(1): m.group(2) for m in re.finditer(r'^\| `(\w+)` \| (.*) \|$', t, re.M)}
names = s.declared(t)
full = {n: 'X' for n in names if n not in s.OPTIONAL_FLAGS}; full['seat_queues'] = '--seat-queue a=b'
caps = re.search(r'DEFAULT_CAPS = \{(.*?)\}', open('tools/plan/replan.py').read(), re.S).group(1)
slots = int(re.search(r'"slots":\s*(\d+)', caps).group(1)); seats = int(re.search(r'"seats":\s*(\d+)', caps).group(1))
mis, null = [], '--null' in sys.argv
def omit_ok(n):
    o = dict(full); o.pop(n, None)
    try: s.render(t, o); return True
    except s.Refused: return False
optional = [n for n, txt in rows.items() if txt.startswith('optional') or '(absent' in txt or 'when absent' in txt]
for n in optional:
    if null and n != 'plan_coordinator_cap': continue
    if not omit_ok(n): mis.append(f'{n}: documented as omittable, render refuses its omission')
if not null:
    m = re.search(r'\((\d+) unless the owner set another\)', rows['plan_slots'])
    if m and int(m.group(1)) != slots: mis.append(f'plan_slots default {m.group(1)} != replan {slots}')
    m = re.search(r'\((\d+) unless the owner set another\)', rows['plan_seats'])
    if m and int(m.group(1)) != seats: mis.append(f'plan_seats default {m.group(1)} != replan {seats}')
    g = open('tools/audit/seat/sweep_gantt.py').read()
    if 'act\\|defer\\|accept [until=' in rows['gantt_acks'] and 'accept value=<ISO>' in g: mis.append('gantt_acks: accept takes value=, not until=')
    m = re.search(r'(\d+) to (\d+) pull requests are open', t)
    if m and int(m.group(2)) < slots: mis.append(f'step (1): {m.group(1)} to {m.group(2)} open PRs vs owner cap {slots} (replan DEFAULT_CAPS)')
for x in mis: print('  ', x)
print(f'MISMATCH={len(mis)}')
