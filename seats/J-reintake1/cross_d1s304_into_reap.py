"""Judge cross-run: D1-s3-04's perturbation (transport arm worker.wait() ->
worker.wait(timeout=_SHUTDOWN_LOCK_TIMEOUT_S), applied in memory exactly as
peer_wait.py --perturb does) applied before D14-s3-02's reap_lock.py.
Run from a worktree root: PYTHONPATH=tests/hastub python3 $HOME/judge/cross_d1s304_into_reap.py
"""
import os, sys, runpy
sys.path.insert(0, "dev/audit/rounds/round11/D1/s3")
sys.argv = ["peer_wait.py"]
import importlib.util
spec = importlib.util.spec_from_file_location("peer_wait", "dev/audit/rounds/round11/D1/s3/peer_wait.py")
pw = importlib.util.module_from_spec(spec); spec.loader.exec_module(pw)
import heatpump_optimizer.coordinator as cm
before = cm._run_in_process
pw.perturb()
print("CROSS perturbation applied:", cm._run_in_process is not before)
sys.argv = ["reap_lock.py"]
runpy.run_path("dev/audit/rounds/round11/D14/s3/reap_lock.py", run_name="__main__")
