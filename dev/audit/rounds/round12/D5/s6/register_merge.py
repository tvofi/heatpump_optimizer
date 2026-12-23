"""D5-s6-01: the ledger merge driver refuses the committed bug-class register its docstring says it merges.

Metric: of the three JSON ledgers merge3 merges plus the register, how many the driver exits 1 on, with conflict markers
        written, when two branches each append one record to the same table of the committed file.
Key: the driver's own exit status and output bytes for the committed file's text.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/register_merge.py [--newline]
      (--newline ends the register with the newline every other ledger has: refused falls 1 -> 0)
Expected: refused=1 (dev/audit/config/bugclasses.json), exact. Null control: the other ledgers merge, 0 refused.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib, io, json, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "tools/merge")
import ledger_merge as M

TABLE = {"dev/audit/config/bugclasses.json": "_rca", "tests/closures.json": "closures",
         "tests/mutation_budgets.json": "last_measured"}


def main():
    t0 = time.process_time(), time.thread_time()
    refused = {}
    for rel, table in TABLE.items():
        text = Path(rel).read_text()
        if "--newline" in sys.argv and not text.endswith("\n"):
            text += "\n"
        end = "\n" if text.endswith("\n") else ""
        fmt = next(f for f in M.FORMATS if any(json.dumps(json.loads(text), ensure_ascii=a, **f) == text.rstrip("\n") for a in (True, False)))
        ascii_only = json.dumps(json.loads(text), **fmt) == text.rstrip("\n")

        def side(name):
            d = json.loads(text)
            d[table][name] = json.loads(json.dumps(list(d[table].values())[-1]))
            return json.dumps(d, ensure_ascii=ascii_only, **fmt) + end
        with tempfile.TemporaryDirectory() as td:
            ps = []
            for n, t in zip("OAB", (text, side("Z-ours"), side("Z-theirs"))):
                ps.append(str(Path(td) / n)); Path(ps[-1]).write_text(t)
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = M.run_driver(*ps, "7", rel)
            got = Path(ps[1]).read_text()
        both = "Z-ours" in got and "Z-theirs" in got and "<<<<<<<" not in got
        refused[rel] = rc != 0
        print(f"{rel}: rc={rc} markers={'<<<<<<<' in got} both_records_merged={both} final_newline={text.endswith(chr(10))} {err.getvalue().strip()[:160]}")
    print(f"RESULT refused={sum(refused.values())} ledgers")
    print(f"RESULT refused_null_control={sum(v for k, v in refused.items() if 'bugclasses' not in k)} ledgers")
    p, t = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={dict(l.split() for l in open("/proc/vmstat")).get("pswpin")}")


main()
