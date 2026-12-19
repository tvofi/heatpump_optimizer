#!/usr/bin/env python3
"""R12 pre-intake D3 slice-1 pre-screen: does the measured closure notice each mutant?

    PYTHONPATH=tests/hastub python3 prescreen.py list  > sites.json        # universe (run from a baseline tree)
    PYTHONPATH=tests/hastub python3 prescreen.py base  TREE OUT TIER        # baseline failing counts per script
    PYTHONPATH=tests/hastub python3 prescreen.py drive TREE SITES OUT TIER [K/N]

Universe: tests/mutation_table.py's inventory, joined to its ledger exactly as
tools/audit/enumerate.py d3-sites joins it, restricted to seat s1's files
(dev/audit/config/scopes.json D3.seats.s1) and to states other than killed/triaged
(i.e. `unrecorded` and `debt:D3-s1`). Count key: a mutant is KILLED when a driver
run on the mutated tree is red and names more failing checks than the same
driver's unmutated baseline (mutation_table.killed); env_drift.py runs as the gate
runs it, `--all <baseline-sha>`, from a worktree whose HEAD is an empty local
commit on the baseline (so the ref is not HEAD). Drivers run cheapest first and
stop at the first kill. TIER names the driver set: A = closure scripts recorded
<= 60 s plus env_drift; B = the 60-400 s closure scripts (stress/edge/backtest excluded).
RESULT lines: `RESULT <anchor> <verdict> <killer|-> ran=<scripts>`.
"""
import json, os, subprocess, sys, time
from pathlib import Path
BASE = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
PKG = "custom_components/heatpump_optimizer/"
FILES = "coordinator optimizer thermal_model sysid defrost flow_lift process_worker batchmath price_model tariff grid_fee dhw_planner".split()
EXCL = {"tests/card.mjs", "tests/card_drift.mjs", "tests/golden.py", "tests/stress.py", "tests/edge.py", "tests/backtest.py"}
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

def mt(tree):
    sys.path.insert(0, str(Path(tree) / "tests"))
    import contextlib
    with contextlib.redirect_stdout(sys.stderr):
        import mutation_table as m
    return m

def secs(tree):
    d = json.load(open(Path(tree) / "tests/closures.json"))
    s = {k: v["seconds"] for k, v in d["recorded"].items()}
    s["tests/env_drift.py"] = 150.0   # measured: 151 s per --all capture with the baseline cache hit
    return s, d["closures"]

def tier(tree, name, file=None):
    s, c = secs(tree)
    cand = [k for k, cl in c.items() if k not in EXCL and (file is None and any(PKG + f + ".py" in cl for f in FILES) or file in (cl if file else []))]
    if name == "A":
        cand = [k for k in cand if s[k] <= 60 or k == "tests/env_drift.py"]
    elif name == "B":
        cand = [k for k in cand if 60 < s[k] <= 400 and k != "tests/env_drift.py"]
    elif name == "C":
        cand = [k for k in cand if s[k] > 400]
    return sorted(cand, key=lambda k: s[k])

def run(tree, script, timeout):
    args = ["--all", BASE] if script == "tests/env_drift.py" else []
    t = time.monotonic()
    try:
        p = subprocess.run([sys.executable, script, *args], cwd=tree, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "PYTHONPATH": "tests/hastub"})
        return p.returncode, p.stdout, p.stderr, time.monotonic() - t, False
    except subprocess.TimeoutExpired:
        return 124, "", "timeout", time.monotonic() - t, True

def main():
    cmd = sys.argv[1]
    if cmd == "list":
        m = mt(".")
        b, inv = m.load_budgets(), m.inventory()
        kb, tr, sv = b.get("killed_by", {}), b.get("survivor_triage", {}), m.load_survivors()
        out = []
        for s_ in inv:
            if not any(s_["file"] == PKG + f + ".py" for f in FILES):
                continue
            a = s_["anchor"]
            st = "killed" if m.disposition_matches(kb.get(a), s_) else "triaged" if m.disposition_matches(tr.get(a), s_) else "unrecorded"
            owner = (tr.get(a) or {}).get("owner") if st == "triaged" and tr[a].get("verdict") == "gap" else \
                (sv.get(a) or {}).get("owner") if st == "unrecorded" and (sv.get(a) or {}).get("old") == s_["old"] else None
            if isinstance(owner, str) and owner.startswith("debt:D3-"):
                st = owner
            if st in ("killed", "triaged"):
                continue
            out.append({**s_, "state": st})
        json.dump(out, sys.stdout, indent=0); print(len(out), file=sys.stderr)
        return
    tree = Path(sys.argv[2]).resolve(); m = mt(tree); s, c = secs(tree)
    if cmd == "base":
        out = Path(sys.argv[3]); res = {}
        if out.exists(): res = json.load(open(out))
        for sc in tier(tree, sys.argv[4]):
            if sc in res: continue
            rc, so, se, dt, to = run(tree, sc, max(300, int(3 * s[sc])))
            r = m.ScriptRun(rc, 0, dt, so, se, to); r = r._replace(failed=m.failing_count(r))
            res[sc] = {"rc": rc, "failed": r.failed, "seconds": round(dt, 1), "tail": (so + se)[-400:]}
            print(f"BASE {sc} rc={rc} failed={r.failed} {dt:.0f}s", flush=True)
            json.dump(res, open(out, "w"), indent=1)
        return
    if cmd == "reach":
        out = Path(sys.argv[3]); res = json.load(open(out)) if out.exists() else {}
        def runner(script, cwd, timeout, extra_args, extra_env):
            t = time.monotonic()
            try:
                pr = subprocess.run([sys.executable, script, *(extra_args or ())], cwd=cwd, capture_output=True, text=True,
                                    timeout=timeout, env={**os.environ, "PYTHONPATH": "tests/hastub", **(extra_env or {})})
                r = m.ScriptRun(pr.returncode, 0, time.monotonic() - t, pr.stdout, pr.stderr)
            except subprocess.TimeoutExpired:
                r = m.ScriptRun(124, 0, time.monotonic() - t, "", "timeout", True)
            return r._replace(failed=m.failing_count(r))
        for sc in tier(tree, sys.argv[4]):
            if sc in res: continue
            args = ["--all", BASE] if sc == "tests/env_drift.py" else None
            got, reach = m.traced_baseline(runner, sc, tree, max(600, int(6 * s[sc])), args, None)
            if reach is not None:
                reach["hits"] = {k: v for k, v in reach["hits"].items() if k.startswith(PKG)}
                reach["problems"] = m.reach_problems(reach)
            res[sc] = reach
            print(f"REACH {sc} rc={got.rc} {got.seconds:.0f}s problems={reach and reach['problems']}", flush=True)
            json.dump(res, open(out, "w"))
        return
    if cmd == "drive":
        sites = json.load(open(sys.argv[3])); out = Path(sys.argv[4]); tname = sys.argv[5]
        bases = json.load(open(Path(sys.argv[4]).parent / f"base_{tname}.json"))
        if len(sys.argv) > 6:
            k, n = map(int, sys.argv[6].split("/")); sites = sites[k - 1::n]
        rp = Path(sys.argv[4]).parent / f"reach_{tname}.json"
        reach = json.load(open(rp)) if rp.exists() else {}
        done = set()
        if out.exists():
            done = {json.loads(l)["anchor"] + "@" + str(json.loads(l)["line"]) for l in out.read_text().splitlines() if l.strip()}
        for site in sites:
            key = site["anchor"] + "@" + str(site["line"])
            if key in done: continue
            path = tree / site["file"]; orig = path.read_text(); lines = orig.splitlines(True)
            assert lines[site["line"] - 1].rstrip("\n") == site["old"], key
            lines[site["line"] - 1] = site["new"] + "\n"
            ran, killer, checks = [], None, []
            m._write_dropping_bytecode(path, "".join(lines))
            try:
                for sc in tier(tree, tname, site["file"]):
                    if sc not in bases: continue
                    if sc in reach and m.reach_skip(reach[sc], site):
                        ran.append(f"{sc.split('/')[-1]}:skip-unreached"); continue
                    rc, so, se, dt, to = run(tree, sc, max(300, int(3 * s[sc])))
                    r = m.ScriptRun(rc, 0, dt, so, se, to); r = r._replace(failed=m.failing_count(r))
                    b = bases[sc]; br = m.ScriptRun(b["rc"], b["failed"], 0, "", "")
                    ran.append(f"{sc.split('/')[-1]}:{rc}:{round(dt)}" + (":T" if to else ""))
                    if not to and m.killed(sc, r, br):
                        killer, checks = sc, m.failed_checks(r)[:5]; break
            finally:
                m._write_dropping_bytecode(path, orig)
            rec = {"anchor": site["anchor"], "file": site["file"], "line": site["line"], "kind": site["kind"], "old": site["old"],
                   "new": site["new"], "state": site["state"], "tier": tname, "verdict": "killed" if killer else "survived",
                   "killer": killer, "checks": checks, "ran": ran}
            with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
            print(f"RESULT {site['anchor']}@{site['line']} {rec['verdict']} {killer or '-'} ran={','.join(ran)}", flush=True)

if __name__ == "__main__":
    main()
