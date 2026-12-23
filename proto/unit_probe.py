"""Round-12 design prototype: the parts 2 and 3 readings, by the seam alone. Run as unload_probe.py; 0 is right."""
import asyncio, logging, os, subprocess, sys, time
from types import SimpleNamespace as NS
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
import harness  # noqa: E402,F401
from heatpump_optimizer import coordinator as cm, log_latch, solve_gate  # noqa: E402


class Hass:
    def __init__(self): self.data, self.jobs, self.config_entries = {}, [], None
    async def async_add_executor_job(self, fn, *a):
        self.jobs.append(fn.__name__)
        return fn(*a)


class Entry:
    domain, options = "heatpump_optimizer", {}
    def __init__(self, i): self.entry_id, self.data, self.runtime_data = f"e{i}", {"indoor_temp_entity": f"sensor.room{i}"}, object()


def forget(hass, entry):
    (log_latch.forget_entry(hass, entry) if hasattr(log_latch, "forget_entry") else log_latch.forget_held(hass))


# D1-s1-73: entry 1 leaves while entry 2's sensor stays bad; a latch of a job name stays too (drc-4)
h, a, b = Hass(), Entry(1), Entry(2)
h.config_entries = NS(async_entries=lambda _d=None: [a, b])
log = []
class H(logging.Handler):
    def emit(self, r): log.append(r.levelno)
log_latch._LOGGER.addHandler(H()); log_latch._LOGGER.propagate = False
keys = ["input_sensor.room2", "process_worker_timeout:e2", "off_loop_timeout:rank"]
for k in [*keys, "input_sensor.room1", "process_worker_timeout:e1"]:
    log_latch.log_held(h, k, True, k)
log.clear(); forget(h, a)
for k in keys: log_latch.log_held(h, k, True, k)
print(f"RESULT s1_73_repeated_warnings={sum(x == logging.WARNING for x in log)} of {len(keys)}")
log.clear()
for k in ("input_sensor.room1", "process_worker_timeout:e1"): log_latch.log_held(h, k, True, k)
print(f"RESULT s1_73_own_latches_not_rewarned={2 - sum(x == logging.WARNING for x in log)}")
# D9-s2-03: what a failed setup's callback leaves, the coordinator's own function run on a stub
h2 = Hass(); live = []
h2.config_entries = NS(async_entries=lambda _d=None: live)
cm._clear_worker_fallback = lambda *_a: None
cm.running_signal = NS(detach=lambda *_a: None, signal_for=lambda *_a: None)
for i in range(200):
    e = Entry(i); live[:] = [e]
    log_latch.log_held(h2, f"process_worker_timeout:e{i}", True, "x")
    cm.HeatPumpOptimizerCoordinator._release_registrations(NS(hass=h2, entry=e, _input_returns=NS(release=lambda: None)))
print(f"RESULT s2_03_latches_left={len(log_latch._HELD_CONDITIONS.get(h2, {}))}")


async def rest():
    for i in range(1000):
        def step(i=i): raise ValueError(i)
        await cm._best_effort_cycle_step(step, "step: %s")
    print(f"RESULT s2_02_causes_kept={len(cm._FENCED_CAUSES)}")
    hs = Hass(); hs.data[solve_gate.WORKER_STOPPING] = True
    async def dead(*_a): raise cm.ProcessWorkerUnavailable("killed")
    real, cm._await_process = cm._await_process, dead
    try: await cm._await_off_loop(hs, len, [])
    except cm.ProcessWorkerUnavailable: pass
    print(f"RESULT s3_04_reruns_while_stopping={len(hs.jobs)}")
    cm._await_process = real
logging.getLogger("heatpump_optimizer.coordinator").disabled = True
cm._LOGGER.disabled = True
asyncio.run(rest())
# D1-s3-71: a 2 MiB job to a worker that never reads; the null worker echoes
import pickle, threading  # noqa: E402
cm._REPLY_FRAME_TIMEOUT_S = 1.0
def send(cmd):
    w = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    cm._PROCESS_WORKER, cm._ensure_worker = w, lambda: w
    out = []
    def go():
        try: out.append(cm._run_in_process(len, (b"x" * 2 ** 21,)))
        except Exception as err: out.append(type(err).__name__)
    t = threading.Thread(target=go, daemon=True); t.start(); t.join(2.5)
    stuck, reaped = t.is_alive(), w.poll() is not None
    w.kill()
    return stuck, out, reaped
s = send(["sleep", "60"])
print(f"RESULT s3_71_send_stuck={int(s[0])}  # {s[1]} worker reaped={s[2]}")
s = send([sys.executable, "-c", "import sys,pickle;f,a=pickle.load(sys.stdin.buffer);sys.stdout.buffer.write(pickle.dumps(('ok',f(*a))));sys.stdout.flush()"])
print(f"RESULT s3_71_null_job_lost={int(s[1] != [2 ** 21])}")
os._exit(0)
