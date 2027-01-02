"""The table of an outage and a change by hand, every order, on a tree.   usage: w10.py <output>...   (cwd = tree)
stays: somebody's value is left.  sent: the plan's value is sent again, once per outage.  open: nobody can tell the device's value from a
person's.  restart: Home Assistant comes back (crash) or the entry reloads; the record is not stored, origin/main is the measure."""
import os, runpy, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).parent
ROWS = [x.split() for x in (HERE / "w10.sh").read_text().split("<<'X'\n")[1].split("\nX\n")[0].splitlines() if x.strip()]
tree = Path.cwd(); os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = [str(tree / p) for p in ("tests/hastub", "tests", "custom_components")]
import solve_state  # noqa
import harness, heatpump_optimizer.coordinator  # noqa
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
for out in sys.argv[1:]:
    for want, script in ROWS:
        r, w = os.pipe()
        child = os.fork()
        if not child:
            os.dup2(w, 1); os.close(r)
            sys.argv = ["hand.py", out, "s:" + script, "4"]
            code = 0
            try:
                runpy.run_path(str(HERE / "hand.py"), run_name="__main__")
            except BaseException as err:  # noqa: BLE001
                print("ERROR", repr(err)[:200])
            sys.stdout.flush(); os._exit(0)
        os.close(w)
        with os.fdopen(r) as f:
            said = f.read().strip().splitlines()
        os.waitpid(child, 0)
        last = said[-1] if said else "NOTHING"
        if "after the event" not in last:
            print(head, out, want, script, "NO RESULT", last, flush=True); continue
        after = last.split("after the event")[1].split("ends at")
        n, end = int(after[0].split()[0]), after[1].strip()
        ours, hand = {"thermostat": ("22", "26.0"), "valve": ("22.0", "26.0"), "circ": ("on", "off")}[out]
        if out == "circ" and want == "stays" and ("51=old" in script or "51=default" in script):
            want = "sent"     # a switch's old value and the one by hand are both off: nothing changed after the outage
        same = (lambda a, b: a == b) if out == "circ" else (lambda a, b: a != "None" and float(a) == float(b))
        verdict = {"stays": "right" if n == 0 and same(end, hand) else "WRONG",
                   "sent": "right" if same(end, ours) and n == script.count("old") + script.count("default") else "WRONG"}.get(want, "-")
        print(f"{head} {out:10} {want:7} {script:48} {verdict:5} calls after {n} {after[0].split(None, 1)[1].strip():46} ends at {end}", flush=True)
print("W10DONE", *sys.argv[:1], flush=True)
