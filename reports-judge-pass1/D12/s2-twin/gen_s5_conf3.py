"""Generality ledger shard wrapper (invokes gen_ledger.py)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_ledger
sys.exit(gen_ledger.run_subset("conf", 88, 132))
