#!/usr/bin/env python3
"""Claim-check engine of seat D6-s7: one executed check list per text unit, verdicts to LEDGER.tsv.

Metric: number of text units of one file, as tools/audit/text_ledger.py enumerate them, whose
        executed check contradicts them (verdict false or stale), keyed on the unit id, i.e. on the
        delivered sentence: a reworded sentence leaves the count.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/claimcheck.py --repo <git repo> [--file F]
Expected: RESULT lines as in REPORT.md, exact (counts).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   Machine: linux x86_64 container, 4 CPUs
Hooks: tools/audit/text_ledger.py:units_of (the units) and every deciding file a check names.
Perturbation: --fix-unit <unit id> drops that sentence from the text given to units_of: count falls by 1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, glob, json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("CLAIM_ROOT") or HERE.parents[5])   # CLAIM_ROOT: a copy of the tree without stray macOS ._* files
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
REPO = None
_git = None


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, errors="replace").stdout


def index():
    """history of the baseline: commits, first-parent merges by PR number, tags"""
    global _git
    if _git is None:
        rows = [l.split("\x1f") for l in git("log", "--format=%H%x1f%cs%x1f%s", BASE).splitlines()]
        pr = {}
        for h, d, s in rows:
            for m in [*re.findall(r"\(#(\d+)\)\s*$", s), *re.findall(r"^Merge pull request #(\d+)", s)]:
                pr.setdefault(int(m), []).append((h, d, s))
        _git = {"sha": {h: (d, s) for h, d, s in rows}, "pr": pr, "keys": sorted(h for h, _, _ in rows)}
    return _git


def find_sha(p):
    import bisect
    k = index()["keys"]
    i = bisect.bisect_left(k, p)
    return k[i] if i < len(k) and k[i].startswith(p) else None


def text(p):
    return (ROOT / p).read_text(encoding="utf-8", errors="replace")


def one(c):
    t = c["t"]
    if t == "path":
        ok = bool(glob.glob(str(ROOT / c["p"]))) ; return ok, "exists" if ok else "absent"
    if t == "nopath":
        ok = not glob.glob(str(ROOT / c["p"])); return ok, "absent" if ok else "exists"
    if t in ("re", "nore", "count"):
        fs = [f for f in glob.glob(str(ROOT / c["p"]), recursive=True) if os.path.isfile(f)]
        if not fs:
            return False, "file absent: " + c["p"]
        r = re.compile(c["re"])
        n = sum(1 for f in fs for l in Path(f).read_text(errors="replace").splitlines() if r.search(l))
        if t == "re":
            return n >= c.get("min", 1), f"{n} matches"
        if t == "nore":
            return n == 0, f"{n} matches"
        return n == c["eq"], f"{n} (claimed {c['eq']})"
    if t == "json":
        v = json.loads(text(c["p"]))
        for k in [x for x in c["key"].split(".") if x]:
            try:
                v = v[int(k)] if isinstance(v, list) else v[k]
            except (KeyError, IndexError, ValueError, TypeError):
                return False, "no key " + k
        return ("eq" not in c or v == c["eq"]), json.dumps(v)[:80]
    if t == "sh":
        e = dict(os.environ, PYTHONPATH="tests/hastub", REPO=REPO, BASE=BASE)
        q = subprocess.run(["bash", "-c", c["cmd"]], cwd=ROOT, env=e, capture_output=True, text=True,
                           errors="replace", timeout=110, stdin=subprocess.DEVNULL)
        o = q.stdout + q.stderr
        ok = ("rc" not in c or q.returncode == c["rc"]) and ("out" not in c or bool(re.search(c["out"], o, re.M | re.S)))
        return ok, f"rc={q.returncode} " + " ".join(o.split())[:90]
    if t == "merged":        # PR reached the baseline's history; optional sha prefix, date, subject regex
        hits = index()["pr"].get(int(c["pr"]), [])
        if c.get("sha"):
            hits = [h for h in hits if h[0].startswith(c["sha"])]
        if c.get("date"):
            hits = [h for h in hits if h[1] == c["date"]]
        if c.get("subj"):
            hits = [h for h in hits if re.search(c["subj"], h[2], re.I)]
        return bool(hits), (f"{hits[0][0][:9]} {hits[0][1]} {hits[0][2][:60]}" if hits else "no such merge in history")
    if t == "at":            # a dated record read at its own commit: path at rev exists / matches `re` on its joined text
        q = subprocess.run(["git", "-C", REPO, "show", f"{c['rev']}:{c['p']}"], capture_output=True, text=True, errors="replace")
        if q.returncode or "re" not in c:
            return q.returncode == 0, f"{c['p']} at {c['rev'][:9]}: " + ("absent" if q.returncode else "exists")
        m = re.search(c["re"], " ".join(q.stdout.split()))
        return bool(m), f"at {c['rev'][:9]}: " + (m.group(0)[:80] if m else "no match")
    if t == "nomerge":       # the PR has NOT reached the baseline's history (what "in review" states)
        h = index()["pr"].get(int(c["pr"]), [])
        return not h, f"merged as {h[0][0][:9]} {h[0][1]}" if h else "not merged"
    if t == "sha":           # commit is in the baseline's history; optional date, subject regex
        h = find_sha(c["sha"])
        if not h:
            return False, "sha not in history"
        d, s = index()["sha"][h]
        return (not c.get("date") or c["date"] == d) and (not c.get("subj") or bool(re.search(c["subj"], s, re.I))), f"{d} {s[:60]}"
    if t == "tag":           # a release tag; optional: contains a sha prefix
        r = git("rev-parse", "-q", "--verify", c["v"] + "^{commit}").strip()
        if not r:
            return False, "no tag"
        if c.get("has"):
            h = find_sha(c["has"])
            if not h:
                return False, "sha not in history"
            rc = subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", h, r]).returncode
            return rc == 0, "contained" if rc == 0 else "not contained"
        return True, r[:9]
    raise ValueError("unknown check type " + t)


def run(checks):
    out, ok = [], True
    for c in checks:
        try:
            r, v = one(c)
        except Exception as x:          # a broken check is never a verdict
            r, v = None, f"CHECK-ERROR {type(x).__name__}: {x}"
        ok = None if r is None or ok is None else ok and r
        out.append(("ok " if r else "ERR " if r is None else "NO ") + v)
    return ok, " ; ".join(out)


def main():
    global REPO
    a = argparse.ArgumentParser()
    a.add_argument("--repo", required=True); a.add_argument("--file"); a.add_argument("--fix-unit")
    a.add_argument("--rows", default=str(HERE / "checks.jsonl")); a.add_argument("--ledger", default=str(HERE / "LEDGER.tsv"))
    o = a.parse_args(); REPO = o.repo
    sys.path.insert(0, str(ROOT / "tools/audit"))
    import text_ledger as T
    rows = {}
    for l in open(o.rows):
        r = json.loads(l); rows[r["unit"]] = r
    files = sorted({u.split("#")[0] for u in rows})
    if o.file:
        files = [f for f in files if f == o.file]
    units = []
    for f in files:
        src = T.read(str(ROOT), f)
        us = T.units_of(f, src, "D6") if T.units_of.__code__.co_varnames[0] == "path" else T.units_of(src, f, "D6")
        units += [u for u in us if u[0] != o.fix_unit]
    todo = [u for u in units if rows[u[0]]["kind"] == "claim"]
    index()
    with ThreadPoolExecutor(4) as ex:
        res = dict(zip([u[0] for u in todo], ex.map(lambda u: run(rows[u[0]].get("checks", [])), todo)))
    per, errs, mism = {}, 0, 0
    with open(o.ledger if not (o.file or o.fix_unit) else os.devnull, "w") as L:
        L.write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n")
        for uid, line, _, _ in units:
            r = rows[uid]; cl = lambda s: " ".join(str(s).split())
            if r["kind"] != "claim":
                L.write(f"{uid}\t{line}\tno-claim\t\t\t-\t\n"); continue
            ok, v = res[uid]; want = r["verdict"]; n = per.setdefault(uid.split("#")[0], {})
            if want == "unverifiable":
                ver = want; v = v or "no deciding source"
            elif ok is None:
                ver = "unverifiable"; errs += 1; print("ERR", uid, v)
            else:
                ver = "true" if ok else (want if want in ("false", "stale") else "false")
                if (ver == "true") != (want == "true"):
                    mism += 1; print("MISMATCH", uid, want, v)
            n[ver] = n.get(ver, 0) + 1
            cmd = json.dumps(r.get("checks") or "searched tree and history", ensure_ascii=False)
            L.write(f"{uid}\t{line}\tclaim\t{cl(cmd)}\t{cl(v) or '-'}\t{ver}\t{cl(r.get('truth', '')) if ver != 'true' else ''}\n")
            if ver in ("false", "stale"):
                print(f"{ver.upper()} {uid} L{line}: {cl(r.get('truth', ''))}")
    for f, n in sorted(per.items()):
        print(f"RESULT contradicted[{f}]={n.get('false', 0) + n.get('stale', 0)} units")
    print(f"RESULT claims={sum(sum(n.values()) for n in per.values())} units")
    for k in ("true", "false", "stale", "unverifiable"):
        print(f"RESULT {k}={sum(n.get(k, 0) for n in per.values())} units")
    print(f"RESULT check_errors={errs} units\nRESULT mismatches={mism} units")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "0"))
    return 1 if errs or mism else 0


if __name__ == "__main__":
    sys.exit(main())
