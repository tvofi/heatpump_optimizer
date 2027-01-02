"""The whole matrix of hand.py and the houses of house.py on a tree, imports loaded once.   usage: all.py   (cwd = tree)"""
import os, runpy, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).parent
tree = Path.cwd(); os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = [str(tree / p) for p in ("tests/hastub", "tests", "custom_components")]
import solve_state  # noqa
import harness, heatpump_optimizer.coordinator  # noqa
print("head", subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(), flush=True)
A = "none lost cut_old cut_default reboot_old reboot_default drift clamp hand hand_before hand_soon hand_soon_before blip_hand".split()
jobs = [("hand.py", o, c, "12") for o in ("thermostat", "valve", "circ") for c in A] + [("hand.py", "valve", "drift_moves", "12")]
jobs += [("hand.py", o, c, "12") for o in ("curve", "dhw", "space") for c in "none lost cut_old hand hand_before drift clamp".split()]
jobs += [("house.py", s, h) for s, h in (("valve_reverts", "24"), ("valve_person", "12"), ("valve_person_knob", "12"), ("curve_refused", "24"), ("circ_refused", "24"),
                                        ("supply_refused", "24"), ("cut_ok", "4"), ("cut_refused", "4"), ("cut_late", "4"))]
for job in jobs:
    r, w = os.pipe()
    child = os.fork()
    if not child:
        os.dup2(w, 1); os.close(r)
        sys.argv = list(job)
        try:
            runpy.run_path(str(HERE / job[0]), run_name="__main__")
        except BaseException as err:  # noqa: BLE001
            print("ERROR", repr(err)[:200])
        sys.stdout.flush(); os._exit(0)
    os.close(w)
    with os.fdopen(r) as f:
        said = f.read().strip().splitlines()
    os.waitpid(child, 0)
    print(*job[1:], "|", " ".join((" // ".join(said[-3:]) if job[0] == "house.py" else said[-1] if said else "NOTHING").split())[:420], flush=True)
print("ALLDONE", flush=True)
