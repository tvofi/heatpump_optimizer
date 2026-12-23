"""Run a harness of this directory with one const.py number changed in memory (its perturbation).
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/with_const.py NAME=VALUE <harness.py>"""
import runpy, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), "custom_components", "tests", "tests/hastub"]
from heatpump_optimizer import const
name, value = sys.argv[1].split("=")
assert hasattr(const, name); setattr(const, name, type(getattr(const, name))(float(value)))
script = str(Path(__file__).resolve().parent / sys.argv[2]); sys.argv = [script]
runpy.run_path(script, run_name="__main__")
