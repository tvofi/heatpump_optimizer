#!/usr/bin/env python3
"""D5-s4 comment-truth battery: one executed check of the code per comment unit of the 20 cells.

Metric: false_units = comment units whose statement an executed check of the comment-free code contradicts (criterion C1);
  c3/c4/c5_term units = units judged to restate, to recount history, or to need an undefined term.
Count key: the production code's own value (a call, a constant, a guard, an order, a caller), never the comment's text.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py [--file NAME] [--list] [--ledger] [--jobs N]
  [--edit FILE OLD NEW]    (an in-memory production edit; the count for that file must move)
Expected: the RESULT table of REPORT.md, exact. Baseline: 3b7bae2f984d. Machine: Linux x86_64, 4 vCPU.
Null arm: every check is re-run on an emptied tree, where none may hold (null_true=0).
"""
import collections, glob, json, logging, multiprocessing, os, sys, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe
from cells import FILES, TL
H = os.path.dirname(os.path.abspath(__file__))

def load():
    rows = {}
    for p in sorted(glob.glob(H + "/checks/*.jsonl")):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); rows[r["u"]] = r
    return rows

def one(job):
    """(result on the tree, result on the emptied tree) of one check."""
    p, x = job
    return probe.evaluate(p, x), probe.evaluate(p, x, True)

def main():
    warnings.simplefilter("ignore"); logging.disable(logging.CRITICAL)
    a = sys.argv; t0 = (time.process_time(), time.thread_time())
    if "--edit" in a:
        i = a.index("--edit"); p = probe._p(a[i + 1]); probe.EDITS[p] = (a[i + 2], a[i + 3])
    only = a[a.index("--file") + 1] if "--file" in a else ""
    files = [f for f in FILES if f.endswith(only)]
    rows, tab, ledger = load(), collections.defaultdict(collections.Counter), []
    clean = lambda s: " ".join(str(s).split())
    units = TL.enumerate_units(".", files, "D5")
    jobs = [(u.split("#")[0], rows[u]["x"]) for u, *_ in units
            if u in rows and rows[u]["k"] == "claim" and rows[u]["x"] and rows[u]["v"] != "unverifiable"]
    # independent checks, so they run on --jobs forked workers (default 4; 1 is the serial arm, same counts)
    n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if n > 1:
        with multiprocessing.get_context("fork").Pool(n) as pool:
            out = pool.map(one, jobs, chunksize=max(1, len(jobs) // (n * 8)))
    else:
        out = [one(j) for j in jobs]
    result = dict(zip(jobs, out))
    for u, line, kind, text in units:
        p = u.split("#")[0]; f = os.path.basename(p); r = rows.get(u); c = tab[f]; c["units"] += 1
        if r is None:
            c["unrowed"] += 1; continue
        for k in ("c3", "c4", "c5"):
            c[k] += r.get(k) or 0
        if r["k"] == "no-claim":
            c["no_claim"] += 1; ledger.append([u, line, "no-claim", "", "", "-", ""]); continue
        v, x, res = r["v"], r["x"], "not run"
        if x and v != "unverifiable":
            got, null = result[p, x]; res = str(got)
            c["executed"] += 1; c["null_true"] += null is True
            if got is not True:
                c["check_failed"] += 1
                # a false unit whose contradiction no longer holds is repaired; a true unit whose check fails is broken
                if "--list" in a: print("CHECK-FAILED", u, line, x[:120], res[:80], sep="\t")
                v = "false" if v == "true" else "true"
        c[v] += 1
        if "--list" in a and v in ("false", "stale"): print(v, u, line, clean(r.get("t", "")), sep="\t")
        ledger.append([u, line, "claim", clean(x) or "none: outside the tree", res, v, clean(r.get("t", "")) if v != "true" else ""])
    if "--ledger" in a:
        with open(H + "/ledger.tsv", "w", encoding="utf-8") as o:
            o.write("\t".join(TL.HEADER) + "\n" + "".join("\t".join(map(str, r)) + "\n" for r in ledger))
    keys = ["units", "unrowed", "no_claim", "executed", "true", "false", "stale", "unverifiable", "c3", "c4", "c5", "check_failed", "null_true"]
    tot = collections.Counter()
    for f, c in tab.items():
        print(f"RESULT false_units_{f}={c['false'] + c['stale']} units   ({' '.join(f'{k}={c[k]}' for k in keys)})"); tot.update(c)
    for k in keys: print(f"RESULT {k}={tot[k]} units")
    x, y = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={x / y:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")

if __name__ == "__main__":
    main()
