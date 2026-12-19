"""Shipped J with production's candidates + one structured seed (SEED_IDX) per call. Run: SEED_IDX=i PYTHONPATH=tests/hastub python3 sip_one.py CELL..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import race
for cell in sys.argv[1:]:
    cap, opt, res = race.capture_cell(cell, "seeds-in-production")
    print(f"RESULT {cell} seed={os.environ.get('SEED_IDX')} J={res.objective_value:.6f} bill={res.predicted_cost:.4f}")
