#!/usr/bin/env python3
"""A05 D5 harness: pump_mode.py's docstring says HEATDHW/COOLDHW concurrency "contradicts the comment
in ``_commanded_power`` that "the compressor serves them one at a time""; look for that comment.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key: the quoted phrase, searched in the source of the function the docstring names
(HeatPumpOptimizerCoordinator._commanded_power, located by ast in coordinator.py, its docstring and
comments included). found=0 means the comment the docstring argues against does not exist.
Also executed: pump_mode.MODES[HEATDHW].concurrent and [COOLDHW].concurrent (the premise itself).
Null control: the same search for "concurrent" in that function finds the current wording.
"""
import argparse, ast, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, os.path.join(root, "tests/hastub")); sys.path.insert(0, root)
pkg = os.path.join(root, "custom_components/heatpump_optimizer")
doc = open(os.path.join(pkg, "pump_mode.py"), encoding="utf-8").read().split('"""')[1]
quote = re.search(r'``(\w+)`` that "([^"]+)"', " ".join(doc.split()))
func, phrase = quote.group(1), quote.group(2)
csrc = open(os.path.join(pkg, "coordinator.py"), encoding="utf-8").read()
node = next(n for n in ast.walk(ast.parse(csrc)) if isinstance(n, ast.FunctionDef) and n.name == func)
body = "\n".join(csrc.splitlines()[node.lineno - 1:node.end_lineno])
from custom_components.heatpump_optimizer import pump_mode
conc = int(pump_mode.MODES[pump_mode.MODE_HEAT_DHW].concurrent and pump_mode.MODES[pump_mode.MODE_COOL_DHW].concurrent)
print(f"RESULT quoted_comment_found={int(phrase in ' '.join(body.split()))}")
print(f"RESULT concurrency_premise={conc}")
print(f"RESULT null_concurrent_word_found={int('concurrent' in body)}")
print("function:", func, "lines", node.lineno, node.end_lineno, "| phrase:", phrase)
