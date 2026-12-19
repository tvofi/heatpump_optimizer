#!/usr/bin/env python3
"""Count sentences over 40 words in the D5 comment units of one file (criterion C5).
Usage (from the worktree root): python3 <this> <file>  -> prints the count."""
import sys, os, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.getcwd(), "tools/audit"))
import text_ledger as tl
spec = importlib.util.spec_from_file_location("c5lib", os.path.join(here, "c6_c5count_lib.py"))
lib = importlib.util.module_from_spec(spec); spec.loader.exec_module(lib)
f = sys.argv[1]
n = sum(len(lib.long_sentences(k, t)) for _, _, k, t in tl.units_of(f, tl.read(".", f), "D5"))
print(n)
