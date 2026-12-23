"""Metric: claim units of the 23 files that the executed check refutes (the check expression, true of the code when the sentence is true,
evaluates False), per file. contradicted = rows whose recorded verdict differs from the run. Each check runs in its own forked process.
Hooks the production modules each LEDGER.tsv `command` names (M('...'), checkenv.py). Expected: contradicted=0, refuted as the ledger, exact.
Perturbation: --edit NAME=VALUE sets a const.py number in memory; DEFAULT_MAIN_FUSE_A=16 takes refuted for entry_config.py from 2 to 1,
SOLAR_APERTURE_MIN=0.3334 takes de.json down by 2.
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/run_ledger.py [--edit NAME=VALUE]"""
import contextlib, io, json, multiprocessing, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E, label_keys as L, unitmap as U
if "--edit" in sys.argv:
    name, value = sys.argv[sys.argv.index("--edit") + 1].split("=")
    assert hasattr(E.M("const"), name); setattr(E.M("const"), name, float(value))
key = {uid: (k, t) for uid, k, t in U.keyed_units()}
rows = [r.split("\t") for r in (U.HERE / "LEDGER.tsv").read_text(encoding="utf-8").splitlines()[1:]]

def one(cmd):
    """One check in its own forked process: a check that stubs production must not reach the next."""
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(null):
        try: return cmd, E.run(cmd)
        except Exception as err: return cmd, f"{type(err).__name__}: {err}"

todo = sorted({r[3] for r in rows if r[2] == "claim" and r[5] != "unverifiable" and r[3] != "label_keys.verdict"})
for m in ("optimizer", "coordinator", "config_flow", "services", "sensor"): E.M(m)     # loaded once, shared by the forks
with multiprocessing.get_context("fork").Pool(4, maxtasksperchild=1) as pool:
    cache = dict(pool.imap_unordered(one, todo, chunksize=1))
bad, per, refuted = [], Counter(), Counter()
for uid, line, kind, cmd, result, verdict, truth in rows:
    if kind != "claim": continue
    per[uid.split("#")[0].rsplit("/", 1)[-1], verdict] += 1
    if verdict == "unverifiable": continue
    ok = L.verdict(*key[uid])[0] if cmd == "label_keys.verdict" else cache[cmd]
    refuted[uid.split("#")[0].rsplit("/", 1)[-1]] += ok is False
    if ok is not (verdict == "true"): bad.append((uid, verdict, ok))
for b in bad[:40]: print("CONTRADICTED", *b)
for (f, v), n in sorted(per.items()): print(f"RESULT {f}:{v}={n} rows")
for f, n in sorted(refuted.items()):
    if n: print(f"RESULT refuted:{f}={n} rows")
print(f"RESULT refuted_total={sum(refuted.values())} rows")
print(f"RESULT claims={sum(per.values())} rows"); print(f"RESULT distinct_checks={len(cache)} count")
print(f"RESULT false_or_stale={sum(n for (f, v), n in per.items() if v in ('false', 'stale'))} rows")
print(f"RESULT contradicted={len(bad)} rows")
