"""Defect controls in the joined tree. mut.py <set> <procs>. Each mutant gets its own copy of the tree.
Sets: whole (each member's production diff reversed), savers (each saver's own line put back),
old (the same savers in the member's tree, old test place)."""
import os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ["JOIN_TREE"]; OUT = os.environ["JOIN_OUT"]; C = "custom_components/heatpump_optimizer/"
MAIN = "33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65"
HEAD = os.environ.get("JOIN_HEAD", "5a84ca0d97c8a9a8ca8dc6d6e253eee7f96f5965")
M = {"tibber": "156367a436ca8655c59cc10465909b1976879319", "store": "f18e685fe34e39622ea273a71079d103f9166a6f",
     "loop": "c626824436f5d5c9c7278bab654d79bab4a16707", "block": "c4e55564b1c1e83287bf94a0c545944baed72bdc"}
PY = sys.executable


def git(*a, raw=False):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True)
    assert r.returncode == 0, r.stderr.decode()
    return r.stdout if raw else r.stdout.decode()


def tree(name, rev):
    d = f"{OUT}/t/{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    p = subprocess.Popen(["git", "archive", rev], cwd=ROOT, stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", d], stdin=p.stdout, check=True); p.wait()
    return d


def run(d, script, timeout=3600):
    env = dict(os.environ, PYTHONPATH=f"{d}/tests:{d}/tests/hastub", PYTHON=PY, OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    t = time.time()
    r = subprocess.run([PY, f"tests/{script}"], cwd=d, env=env, capture_output=True, text=True, timeout=timeout)
    L = r.stdout.splitlines()
    fails = [x.strip() for x in L if re.match(r"\s*FAIL", x)]
    oks = sum(bool(re.match(r"\s*ok\b", x)) for x in L)
    tail = r.stderr.strip().splitlines()[-1:] if r.returncode else []
    return f"{script} rc={r.returncode} ok={oks} fail={len(fails)} {time.time()-t:.0f}s", fails, tail


def report(name, script, d):
    head, fails, tail = run(d, script)
    with open(f"{OUT}/mut-{SET}.txt", "a") as f:
        f.write(f"{name} | {head}\n" + "".join(f"      {x[:420]}\n" for x in fails[:12])
                + "".join(f"      STDERR {x[:300]}\n" for x in tail))


def edit(d, file, old, new):
    p = f"{d}/{C}{file}"; s = open(p).read()
    assert s.count(old) == 1, (file, old, s.count(old))
    open(p, "w").write(s.replace(old, new))


PERSIST = ("boost.py", "lambda: _store(coord).async_save(lambda: _store_payload(held_for(coord)))",
           "lambda: _store(coord).async_save(_store_payload(held_for(coord)))")
SCHEDULE = ("boost.py", "coord.tasks.spawn(_persist_restored(coord))", "coord.tasks.spawn(persist(coord))")
SAVERS = {  # the document built before the wait again, one saver at a time
    "none": (),
    "pump_duty": (("arbiter_record.py", "store.async_save(lambda: {", "store.async_save({"),),
    "boost persist": (PERSIST,),
    "boost schedule": (SCHEDULE,),
    "boost both": (PERSIST, SCHEDULE),
    "room_source": (("boost.py",
                     "        return\n    await session_restored(coord)\n    now = dt_util.now()\n    if throttle",
                     "        return\n    now = dt_util.now()\n    if throttle"),),
    "manual_plan": (("coordinator.py",
                     "            lambda: {} if self._manual_override is None else self._manual_override.to_dict()))",
                     "            {} if self._manual_override is None else self._manual_override.to_dict()))"),),
    "snapshots": (("coordinator.py", "self._snapshot_store.async_save(lambda: self._snapshot_ring.as_dict())",
                   "self._snapshot_store.async_save(self._snapshot_ring.as_dict())"),),
    "dhw_profile": (("dhw_learning.py", "                lambda: {\n                    **self.payload(),",
                     "                {\n                    **self.payload(),"),),
    "dhw_draws": (("dhw_learning.py", "self.draws_store.async_save(self.draws_payload)",
                   "self.draws_store.async_save(self.draws_payload())"),),
    "legionella": (("legionella.py", "self.store.async_save(lambda: stored_form(self._snapshot()))",
                    "self.store.async_save(stored_form(self._snapshot()))"),),
    "notifier": (("notifier.py", 'self._store.async_save(lambda: {"sent": dict(self._sent)})',
                  'self._store.async_save({"sent": dict(self._sent)})'),),
    "room_record": (("room_record.py", "rec.store.async_save(lambda: stored(rec.history))",
                     "rec.store.async_save(stored(rec.history))"),),
    "tank_memory": (("tank_memory.py", "self.store().async_save(self._document)",
                     "self.store().async_save(self._document())"),),
    "store calls before the wait": (("store.py",
                                     "        self._digest = None\n        if asyncio.current_task() not in",
                                     "        self._digest = None\n        data = data() if callable(data) else data\n"
                                     "        if asyncio.current_task() not in"),),
}


def saver(name, rev, script, tag):
    d = tree(f"{tag}-{re.sub(r'[^a-z_]', '-', name)}", rev)
    for f, a, b in SAVERS[name]:
        edit(d, f, a, b)
    report(name, script, d); shutil.rmtree(d)


def whole(name, scripts):
    d = tree(f"whole-{name}", HEAD)
    mb = git("merge-base", MAIN, M[name]).strip()
    p = git("diff", "--binary", "--full-index", "--no-renames", mb, M[name], "--",
            "custom_components/heatpump_optimizer/*.py", raw=True)
    r = subprocess.run(["patch", "-R", "-p1", "-s", "--no-backup-if-mismatch"], cwd=d, input=p, capture_output=True)
    assert r.returncode == 0, (name, r.stdout.decode(), r.stderr.decode())
    with ThreadPoolExecutor(2) as px:
        list(px.map(lambda s: report(f"{name} reversed", s, d), scripts))
    shutil.rmtree(d)


SET, N = sys.argv[1], int(sys.argv[2])
open(f"{OUT}/mut-{SET}.txt", "w").close()
with ThreadPoolExecutor(N) as px:
    if SET == "whole":
        jobs = [("store", ["features_surface.py"]), ("loop", ["features_model.py", "guard_pins.py"]),
                ("block", ["features_actuation.py", "block_duty.py"]), ("tibber", ["features.py", "features_plan.py"])]
        list(px.map(lambda j: whole(*j), jobs))
    elif SET == "savers":
        list(px.map(lambda n: saver(n, HEAD, "features_surface.py", "new"), SAVERS))
    elif SET == "old":
        list(px.map(lambda n: saver(n, M["store"], "features_cycle.py", "old"), SAVERS))
with open(f"{OUT}/mut-{SET}.txt", "a") as f:
    f.write("END\n")
