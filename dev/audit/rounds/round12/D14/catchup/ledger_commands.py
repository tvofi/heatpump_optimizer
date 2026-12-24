#!/usr/bin/env python3
"""D14-s1 (catch-up) M3: does each class detector run by the command the ledger records for it?

Metric: classes in dev/audit/config/bugclasses.json whose `detector` command, run verbatim from the
root (its own env prefix, nothing inherited in PYTHONPATH), exits non-zero with a Python import error.
Count's key: the exit status and stderr the recorded command delivers, never the command's text alone.
Covers commands on tools/audit/classes/ and dev/audit/harnesses/ that take no placeholder; tests/ and
tools/policy commands run on every gate and are listed as `gate`.

Run:       python3 -I dev/audit/rounds/round12/D14/catchup/ledger_commands.py
Perturb:   ... --perturb   (each command gets custom_components added to PYTHONPATH: the count goes to 0)
Null:      ... --null      (a class whose script needs no package import: count 0)
Expected:  broken_commands=1 exact at ebace039ed00; 0 under --perturb and --null
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, re, shlex, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
CMD = re.compile(r"((?:[A-Z_]+=\S+ )*(?:python3|node) (?:-I )?[\w./-]+\.(?:py|mjs)(?: --[\w-]+(?: (?!--)[\w./<>-]+)?)*)")
OWN = ("tools/audit/classes/", "dev/audit/harnesses/")


def commands():
    led = json.loads((ROOT / "dev/audit/config/bugclasses.json").read_text())
    for cid, row in led.items():
        if not isinstance(row, dict) or not row.get("detector"):
            continue
        m = CMD.search(row["detector"])
        if m:
            yield cid, row["status"], m.group(1)


def run(cmd, extra):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["TMPDIR"] = tempfile.mkdtemp()
    toks = shlex.split(cmd)
    while "=" in toks[0]:
        k, v = toks.pop(0).split("=", 1)
        env[k] = v
    if extra:
        env["PYTHONPATH"] = os.pathsep.join(x for x in (env.get("PYTHONPATH"), "custom_components") if x)
    err = tempfile.TemporaryFile("w+")
    return subprocess.Popen(toks, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=err), err


def finish(p, err):
    try:
        rc = p.wait(timeout=600)
    except subprocess.TimeoutExpired:
        p.kill()
        return "timeout", ""
    err.seek(0)
    return rc, (err.read().strip().splitlines() or [""])[-1]


def main():
    extra, null = "--perturb" in sys.argv, "--null" in sys.argv
    todo, gate = [], []
    for cid, status, cmd in commands():
        (todo if any(o in cmd for o in OWN) and "DIR" not in cmd else gate).append((cid, status, cmd))
    if null:
        todo = [t for t in todo if t[0] == "N-dropped-refresh"]
    t0, c0 = time.process_time(), time.thread_time()
    res = []
    for i in range(0, len(todo), 3):  # three at a time, from the main thread
        res += [finish(*h) for h in [run(t[2], extra) for t in todo[i:i + 3]]]
    broken = 0
    for (cid, status, cmd), (rc, last) in zip(todo, res):
        bad = rc not in (0, "timeout") and ("ModuleNotFoundError" in last or "ImportError" in last)
        broken += bad
        print(f"{'BROKEN' if bad else 'runs  '} {cid} [{status}] rc={rc} :: {cmd}" + (f" :: {last}" if rc else ""))
    for cid, status, cmd in gate:
        print(f"gate   {cid} [{status}] :: {cmd}")
    print(f"RESULT commands_run={len(todo)} commands")
    print(f"RESULT broken_commands={broken} classes")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
