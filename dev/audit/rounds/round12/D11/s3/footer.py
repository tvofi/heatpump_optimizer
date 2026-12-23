"""The three contention lines every harness here prints, measured at the end of its run.

metric: thread_factor = process CPU / main-thread CPU of the harness itself; load1; pages swapped in on the host since the harness started
run:    imported by the harnesses beside it   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
"""
import os, time
def _swap():
    with open("/proc/vmstat") as f: return next(int(l.split()[1]) for l in f if l.startswith("pswpin "))
_S0 = _swap()
def footer():
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={_swap() - _S0} count")
