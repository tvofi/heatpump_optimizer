"""What the user reads when the operating system kills the solve worker for its memory.

usage (from the tree under test): PYTHONPATH=tests/hastub python3 oom_message.py
Builder: the reviewer. RESULT claims_deadline=1: the published error names a 30 minute deadline though the worker died at once.
"""
import asyncio, os, signal, sys, time
sys.path[:0] = [os.path.join(os.getcwd(), "custom_components"), os.path.join(os.getcwd(), "tests", "hastub"), os.path.join(os.getcwd(), "tests")]
from heatpump_optimizer import coordinator as C, solve_gate, worker_pipe


class Hass:
    data = {}

    async def async_add_executor_job(self, fn, *args):
        return await asyncio.get_running_loop().run_in_executor(None, fn, *args)


async def main():
    pid = C._run_in_process(os.getpid, ())
    began = time.monotonic()
    try:
        C._run_in_process(os.kill, (pid, signal.SIGKILL))
    except Exception as err:
        dead = err
    took = time.monotonic() - began

    async def killed(*_a):
        raise dead
    C._await_process = killed
    gate = solve_gate.SolveGate()
    solve_gate.CURRENT.set(gate)
    try:
        await C._await_optimize(Hass(), None, None)
    except Exception as err:
        key = getattr(err, "translation_key", None)
        import json
        text = json.load(open("custom_components/heatpump_optimizer/strings.json"))["exceptions"][key]["message"]
        text = text.format(**(getattr(err, "translation_placeholders", None) or {}))
        print(f"worker died after {took:.2f} s; cause {type(err.__cause__).__name__}: {err.__cause__}")
        print("shown:", text)
        print("deadline kill counted:", isinstance(err.__cause__, worker_pipe.SolveDeadline))
        print(f"RESULT claims_deadline={int('30 min' in text)}")
    C._shutdown_process_pool()

asyncio.run(main())
