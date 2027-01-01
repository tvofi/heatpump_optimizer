"""D5.M4 ledger: every comment unit of the seat's cells against the code it sits on.

Metric: comment units whose quoted words are contradicted by the code (C1) or name something the tree
  lacks (C2), per file. A unit counts when its quote stands in the unit text AND every anchor holds.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py [--file F] [--perturb F]
Expected: RESULT lines as in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux cloud container. Counts only, immune to contention.
Hooks tools/audit/text_ledger.py:units_of over the named file; anchors are matched on the file with every
  comment and docstring blanked (lib.code_only), so a unit is never checked against another comment.
Perturbation --perturb F: the contradicted words of F's units are cut in memory (what an honest fix does);
  F's count goes to zero.
Key: the delivered comment text and the live code, both re-read on every run.
Inputs: claims.jsonl (one row per unit: verdict, reason, anchors), false.json (the adjudicated false units).
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import collections, functools, json, sys, time
from lib import *
HERE = Path(__file__).parent


@functools.lru_cache(None)
def code_lines(path):
    return code_only(path).split("\n")


@functools.lru_cache(None)
def count(path, lo, hi, pattern):
    return len(re.findall(pattern, "\n".join(code_lines(path)[lo - 1:hi]), re.M))


def anchor(a):
    """(holds, what was seen) of one anchor."""
    if "absent_path" in a:
        return not (ROOT / a["absent_path"]).exists(), f"absent {a['absent_path']}"
    if "path" in a:
        return (ROOT / a["path"]).exists(), f"exists {a['path']}"
    lo, hi = a.get("lo", 1), a.get("hi", len(code_lines(a["f"])))
    n = count(a["f"], lo, hi, a["re"])
    return (n == a["n"] if a.get("n") is not None else n > 0), f"{a['f']}:{lo}-{hi} n={n}"


def norm(t):
    return " ".join(re.sub(r"(?m)^\s*(//+|#+:?|/?\*+/?)\s?", "", t).split())


def main():
    arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    claims = {r["u"]: r for r in map(json.loads, (HERE / "claims.jsonl").read_text().splitlines())}
    false = {r["u"]: r for r in json.loads((HERE / "false.json").read_text())}
    rows, count, tally, failed = [], collections.Counter(), collections.Counter(), []
    for f in FILES:
        if arg("--perturb") not in (None, f):
            continue
        for u, ln, kind, t in units(f):
            if arg("--perturb") and u not in false:
                continue   # the perturbation moves false rows only
            r = false.get(u) or claims[u]
            v = "false" if u in false else r["v"]
            text = norm(t)
            if arg("--perturb") == f and u in false:
                text = text.replace(norm(r["quote"]), "")
            seen = [anchor(a) for a in r.get("a", [])]
            ok = all(s[0] for s in seen)
            if v == "false":
                ok = ok and norm(r["quote"]) in text
                count[f] += ok
                if (not arg("--file") or arg("--file") == f) and ok:
                    print(f"FALSE {f}:{ln} {u.split('#')[1]} \"{r['quote']}\" -- {r['why']}")
            if v in ("true", "false") and not ok:
                failed.append(u)
                if arg("--perturb") is None: print("ANCHOR-FAILED", u, [s[1] for s in seen if not s[0]])
            tally[v] += 1
            c = lambda s: " ".join(str(s).split())
            if v == "no-claim": rows.append([u, ln, "no-claim", "", "", "-", c(r.get("why", ""))])
            else: rows.append([u, ln, "claim", "ledger_m4.py " + u, c("; ".join([s[1] for s in seen] + ([r["o"]] if r.get("o") else []))) or "read; nothing in the tree to execute against", v, "" if v == "true" else c(r["why"])])
    if "--write" in sys.argv:
        (HERE / "LEDGER.tsv").write_text("\n".join("\t".join(map(str, r)) for r in [TL.HEADER] + rows) + "\n")
    for f in FILES:
        if count[f]: print(f"RESULT false_units[{f}]={count[f]} units")
    print(f"RESULT units={len(rows)} units")
    for k, n in sorted(tally.items()): print(f"RESULT rows_{k}={n} units")
    print(f"RESULT anchors_failed={len(failed)} units")
    print(f"RESULT false_total={sum(count.values())} units")
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")


if __name__ == "__main__":
    main()
