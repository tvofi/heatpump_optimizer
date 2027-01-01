#!/usr/bin/env python3
"""Print the steps `<workflow>:<job>:<index>` name (the index step_fail.py prints): their header and run text."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
J = {f"{w}:{j}": b for w, j, b in M.jobs()}
for a in sys.argv[1:]:
    k, i = a.rsplit(":", 1); s = J[k]["steps"][int(i)]
    print(f"##### {a} | {s.get('name')} | if={s.get('if')} | coe={s.get('continue-on-error')} | shell={s.get('shell')}\n{s['run']}")
