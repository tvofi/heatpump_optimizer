"""Judge cross-run: D14-s3-03's perturbation (whatif.schedule_days returns None,
as p10_routes.py's P10_PERTURB_WHATIF=1) applied before D9-s1-04's
h_whatif_loop_block.py. Run from a worktree root:
PYTHONPATH=tests/hastub python3 $HOME/judge/cross_d14s303_into_d9.py [--none]
--none: no perturbation (the same wrapper, unperturbed control)."""
import os, sys, runpy
h = "dev/audit/rounds/round11/D9/s1/h_whatif_loop_block.py"
sys.path.insert(0, os.path.dirname(os.path.abspath(h)))
import d9s1lib  # noqa: F401  (sets the harness's import paths)
from heatpump_optimizer import whatif
if "--none" not in sys.argv:
    whatif.schedule_days = lambda live, sim: None
    print("CROSS schedule_days -> None applied")
sys.argv = [h]
runpy.run_path(h, run_name="__main__")
