#!/usr/bin/env python3
"""One solved house of level_witness.py (its header holds the contract), in a script of its own so a switched re-run solves one house.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/level_house_cindoor1_solved.py
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import level_witness
if __name__ == "__main__":
    sys.exit(level_witness.main("house_cindoor1_solved"))
