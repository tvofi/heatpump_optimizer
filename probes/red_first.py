#!/usr/bin/env python3
"""Which of the group's checks fail where the group's code is not there: the head's tests on the base's production code.

  python3 red_first.py TREE      TREE holds the base's custom_components and the head's tests; suites as in mut.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mut  # noqa: E402

for name in ("dhw", "cycle", "model", "duty"):
    fails, lines = mut.tried(name)
    print(f"{name}: {len(fails)} checks fail, {lines} lines printed", flush=True)
    for f in fails:
        print("   ", f[:200], flush=True)
