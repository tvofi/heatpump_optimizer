"""Judge cross-run: D14-s3-02's perturbation (--reap-on-unload: run
coordinator._shutdown_process_pool after the cancel, on an executor thread)
applied to D1-s3-04's peer_wait transport route: after the stuck transport
call has been given its cap, the reap runs, then the lock is read again.
Run from a worktree root: PYTHONPATH=tests/hastub python3 $HOME/judge/cross_d14s302_into_peer.py
"""
import importlib.util, sys, threading, time
spec = importlib.util.spec_from_file_location("peer_wait", "dev/audit/rounds/round11/D1/s3/peer_wait.py")
pw = importlib.util.module_from_spec(spec); spec.loader.exec_module(pw)
cm = pw.cmod
child_holder = {}
returned, held, outcome, child, el, t = pw.drive("transport", 8.0)
print(f"RESULT transport_lock_held_after={int(held)} (unperturbed read)")
child.terminate = lambda: None  # a terminate the stuck child ignores, as its kill
cm._PROCESS_WORKER = child  # the stuck child is the live worker the reap sees
rt = threading.Thread(target=cm._shutdown_process_pool, daemon=True)
t0 = time.monotonic(); rt.start(); rt.join(15)
print(f"NOTE reap returned={int(not rt.is_alive())} after {time.monotonic()-t0:.1f}s")
print(f"RESULT transport_lock_held_after_reap={int(cm._PROCESS_LOCK.locked())}")
print(f"RESULT transport_call_returned_after_reap={int(not t.is_alive())}")
pw.RELEASE.set()
