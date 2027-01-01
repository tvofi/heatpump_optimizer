#!/usr/bin/env python3
"""Run one test script statement by statement in the current tree, going on past a statement that raises.
Metric: the statements that fail a check or raise; printed as `@@ fail|raise <unit> <line>`, and `@@ END <units run>`.
Run (from a tree root, mutated or not): PYTHONPATH=tests/hastub python3 <this file> <script>
Null control: the unmutated tree prints only `@@ END`."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forkmut as fm
script = sys.argv[1]; path, body, flags, ns = fm.setup(script); n = 0
for i, s in enumerate(body):
    a = fm.fails(ns)
    try: fm.step(s, path, flags, ns)
    except SystemExit:
        if i == len(body) - 1 or "close" in str(getattr(s, "lineno", "")): break
    except BaseException as e: print(f"\n@@ raise {i} {s.lineno} {type(e).__name__}", flush=True)
    if fm.fails(ns) > a: print(f"\n@@ fail {i} {s.lineno}", flush=True)
    n += 1
print(f"\n@@ END {n} of {len(body)} failures={fm.fails(ns)}", flush=True); os._exit(0)
