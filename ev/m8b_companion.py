"""M8-B unchanged, with hybrid_source._finite aliased to const.finite_float where the head deleted it."""
import sys, runpy
sys.path.insert(0, "."); sys.path.insert(0, "harness")
import custom_components.heatpump_optimizer.hybrid_source as h
from custom_components.heatpump_optimizer.const import finite_float
if not hasattr(h, "_finite"): h._finite = finite_float
sys.argv = ["harness/M8-B_parse_agreement.py", "--repo", "."]
runpy.run_path("harness/M8-B_parse_agreement.py", run_name="__main__")
