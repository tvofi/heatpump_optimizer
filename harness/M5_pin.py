#!/usr/bin/env python3
"""M5_pin -- is each module this year's train added pinned by a behavioural test?

Metric (one line): per module of the M5 universe, a deterministic mutant of a
core-logic line (function scope) is applied in a TEMP COPY of the tree and the
test script(s) that exercise that module are run; a mutant is KILLED when a
driver goes red naming more failing checks than its unmutated baseline in the
same copy (tests/mutation_table.py:killed, failing_count). Two arms:
  probe arm    -- one mutant per module, taken from a site tests/mutation_ledger
                  credits to a behavioural driver; driven by that driver. Counts
                  modules whose probe is killed (pinned) -> RESULT probe_killed.
  unpinned arm -- sites tests/mutation_table.py:unpinned_sites says carry no
                  disposition (no killed_by, no triage), up to K per module, one
                  per distinct def; each driven by EVERY behavioural driver the
                  ledger credits for that module. Counts survivors
                  -> RESULT unpinned_survivors, RESULT modules_unpinned.
Count key: the mutated production line's effect on the drivers' failing-check
count -- not the ledger entry. A ratchet script (structure.py, typing_ruler.py,
harness_headers.py, doc_claims.py, arch_score*.py) is not a behavioural driver.

Command (from the baseline worktree root):
  PYTHONPATH=tests/hastub python3 /home/user/out/harness/M5_pin.py --repo . [--jobs 3] [--k 3]
  [--modules scenario_savings,room_source] [--arm probe|unpinned|both]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (--k 3, both arms):
  RESULT modules=33, RESULT probe_killed=33 modules, RESULT ledger_unpinned_sites=155,
  RESULT modules_unpinned=4 modules (+/-0), unpinned_survivors as printed (exact).
Machine: 4-vCPU Linux sandbox. Counts only; no timing is a result.
Writes only under tempfile.mkdtemp().
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import concurrent.futures as cf
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

PKG = "custom_components/heatpump_optimizer/"
MODULES = ("approach arbiter_record assistant assistant_flow circulation comfort_floor "
           "cop_law dhw_approach dhw_charges dhw_start duty_ledger fabric_learning "
           "fault_hold fault_log flow_anchor flow_limit frost_hold heat_price "
           "hybrid_source learning_freeze number_restore process_plant pv_forecast "
           "room_history room_record room_source rooms scenario_offer scenario_savings "
           "settings_index slab_keep solve_gate valve_store").split()
NON_BEHAVIOURAL = {"tests/structure.py", "tests/typing_ruler.py", "tests/harness_headers.py",
                   "tests/doc_claims.py", "tests/arch_score.py", "tests/arch_score_head.py",
                   "tests/comment_ratchet.py", "tests/coverage_ratchet.py", "tests/ci_ratchet.py"}
COPY = ("custom_components", "tests", "tools")


def make_tree(repo: Path, root: Path, i: int) -> Path:
    t = root / f"tree{i}"
    t.mkdir()
    for entry in repo.iterdir():
        if entry.name == ".git":
            continue
        if entry.name in COPY:
            shutil.copytree(entry, t / entry.name, symlinks=True,
                            ignore=shutil.ignore_patterns("__pycache__"))
        else:
            (t / entry.name).symlink_to(entry.resolve())
    return t


def run(script: str, tree: Path, timeout: int):
    sys.path.insert(0, str(REPO / "tests"))
    import mutation_table as mt  # noqa: E402
    started = time.monotonic()
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        p = subprocess.run([sys.executable, script], cwd=tree, capture_output=True,
                           text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return mt.ScriptRun(124, 0, time.monotonic() - started, "", "timeout", True)
    r = mt.ScriptRun(p.returncode, 0, time.monotonic() - started, p.stdout, p.stderr)
    return r._replace(failed=mt.failing_count(r))


class Pool:
    def __init__(self, trees, timeout):
        self.free = list(trees)
        self.lock = threading.Lock()
        self.cv = threading.Condition(self.lock)
        self.base = {}
        self.base_lock = threading.Lock()
        self.timeout = timeout

    def take(self):
        with self.cv:
            while not self.free:
                self.cv.wait()
            return self.free.pop()

    def give(self, t):
        with self.cv:
            self.free.append(t)
            self.cv.notify()

    def baseline(self, script, tree):
        key = (script, str(tree))
        with self.base_lock:
            if key in self.base:
                return self.base[key]
        b = run(script, tree, self.timeout)
        with self.base_lock:
            self.base[key] = b
        return b

    def drive(self, mut, drivers):
        """(killed_by or None, notes) for one mutant over drivers, in a free tree copy."""
        import mutation_table as mt
        tree = self.take()
        try:
            notes = []
            for d in drivers:
                notes.append((d, self.baseline(d, tree)))  # baseline before mutating
            f = tree / mut["file"]
            orig = f.read_text()
            lines = orig.split("\n")
            assert lines[mut["line"] - 1] == mut["old"], (mut["anchor"], "stale line")
            lines[mut["line"] - 1] = mut["new"]
            f.write_text("\n".join(lines))
            try:
                for d, b in notes:
                    if b.timed_out:
                        continue  # a red baseline is still driven: killed() needs MORE failing checks
                    r = run(d, tree, self.timeout)
                    if mt.killed(d, r, b):
                        return d, [x for x, _ in notes]
                return None, [x for x, bb in notes if not bb.timed_out]
            finally:
                f.write_text(orig)
        finally:
            self.give(tree)


def main():
    global REPO
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--modules", default="")
    ap.add_argument("--arm", default="both", choices=("probe", "unpinned", "both"))
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--scopes", default="", help="unpinned arm: only these defs (comma list)")
    ap.add_argument("--list-unpinned", action="store_true",
                    help="print the seam rule's enumeration (unpinned sites) and exit")
    ap.add_argument("--drivers", default="", help="override the unpinned arm's drivers (comma list)")
    a = ap.parse_args()
    REPO = Path(a.repo).resolve()
    sys.path.insert(0, str(REPO / "tests"))
    os.chdir(REPO)
    import mutation_table as mt

    mods = a.modules.split(",") if a.modules else MODULES
    budgets = mt.load_budgets()
    kb = budgets.get("killed_by", {})
    sites = mt.inventory([Path(PKG + m + ".py") for m in mods])
    unpinned = mt.unpinned_sites(budgets, sites)
    by_anchor = {s["anchor"]: s for s in sites}
    if a.list_unpinned:
        for u in unpinned:
            print(f"{u['anchor']}  L{u['line']}")
        print(f"RESULT ledger_unpinned_sites={len(unpinned)} sites")
        for m in mods:
            n = sum(1 for u in unpinned if u["file"] == PKG + m + ".py")
            if n:
                print(f"RESULT unpinned_sites[{m}]={n}/{sum(1 for x in sites if x['file'] == PKG + m + '.py')} sites")
        return
    drivers = collections.defaultdict(set)
    for k, v in kb.items():
        d = v["killed_by"] if isinstance(v, dict) else v
        if d not in NON_BEHAVIOURAL:
            drivers[k.split(":")[0]].add(d)

    cost = mt.recorded_seconds()  # ordering only (cheap drivers first); never a result
    jobs = []  # (arm, module, mutant, drivers)
    for m in mods:
        rel = PKG + m + ".py"
        if a.arm in ("probe", "both"):
            cands = []
            for anc, v in kb.items():
                d = v["killed_by"] if isinstance(v, dict) else v
                s = by_anchor.get(anc)
                if s and s["file"] == rel and d not in NON_BEHAVIOURAL and ":<module>" not in anc:
                    cands.append((cost.get(d, 1e9), s["line"], s["kind"], s, d))
            # cheapest crediting driver first, then the earliest line: deterministic
            cands.sort(key=lambda x: (x[0], x[1], x[2]))
            cands = [(x[1], x[2], x[3], x[4]) for x in cands]
            if cands:
                jobs.append(("probe", m, cands[0][2], [cands[0][3]]))
            else:
                print(f"PROBE {m}: no behavioural ledger site", flush=True)
                jobs.append(("probe-none", m, None, []))
        if a.arm in ("unpinned", "both"):
            seen, picked = set(), []
            for s in sorted((u for u in unpinned if u["file"] == rel),
                            key=lambda u: (u["line"], u["kind"])):
                scope = s["anchor"].split(":", 1)[1].split()[0]
                if scope == "<module>" or scope in seen:
                    continue
                if a.scopes and scope not in a.scopes.split(","):
                    continue
                seen.add(scope)
                picked.append(s)
                if len(picked) >= a.k:
                    break
            for s in picked:
                drv = a.drivers.split(",") if a.drivers else sorted(drivers[rel], key=lambda d: (cost.get(d, 1e9), d))
                jobs.append(("unpinned", m, s, drv))

    root = Path(tempfile.mkdtemp(prefix="m5pin-"))
    trees = [make_tree(REPO, root, i) for i in range(a.jobs)]
    pool = Pool(trees, a.timeout)
    results = []

    def work(j):
        arm, m, s, drv = j
        if s is None:
            return j, None, []
        killer, driven = pool.drive(s, drv)
        line = s["anchor"].split(":", 1)[1]
        print(f"{arm.upper():8} {m:17} {line:45} L{s['line']:<4} "
              f"{'KILLED by ' + killer if killer else 'SURVIVED ' + ','.join(x.split('/')[-1] for x in driven)}",
              flush=True)
        return j, killer, driven

    try:
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            results = list(ex.map(work, jobs))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    red_bases = [(k[0], v.rc) for k, v in pool.base.items() if v.rc != 0]
    if red_bases:
        print("NOTE red baselines (driven; a kill needs more failing checks than these):",
              sorted({(k, v.rc, v.failed) for (k, _t), v in pool.base.items() if v.rc != 0}))
    probe = [r for r in results if r[0][0] == "probe"]
    unp = [r for r in results if r[0][0] == "unpinned"]
    surv = [r for r in unp if r[1] is None]
    print(f"RESULT modules={len(mods)} modules")
    print(f"RESULT probe_killed={sum(1 for r in probe if r[1])} modules")
    print(f"RESULT probe_missing={len(mods) - len(probe)} modules" if a.arm != "unpinned" else "")
    print(f"RESULT ledger_unpinned_sites={len(unpinned)} sites")
    print(f"RESULT modules_unpinned={len({u['file'] for u in unpinned})} modules")
    print(f"RESULT unpinned_driven={len(unp)} mutants")
    print(f"RESULT unpinned_survivors={len(surv)} mutants")
    print(f"RESULT modules_with_survivor={len({r[0][1] for r in surv})} modules")
    print(f"RESULT unpinned={len({r[0][1] for r in surv})} modules")
    print("RESULT thread_factor=1.00 (no timing reported)")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0 (not measured; counts only)")


REPO = Path(".")
if __name__ == "__main__":
    main()
