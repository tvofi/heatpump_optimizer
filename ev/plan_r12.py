import sys, runpy, os
sys.argv=["x","--prelude","exec(open('<seat>/ev/bin/plan_prelude.py').read())","# R12-SEAM-solver-objective (#4690"]
runpy.run_path("<seat>/ev/bin/plan_block.py", run_name="__main__")
