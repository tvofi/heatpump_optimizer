"""Kit overlay (mut-pindown, 2026-12-06): per-mutant checkpoint and a time slice for `--drain`.

Cause: the cloud session kills a background command at 7200 s, and a module's drain (baselines, null
control, then one run per mutant per driver until a kill) outlives it; b02, b03, b10 and b12 were killed
mid-module with nothing reported. `install(m, ckpt, head, slice_end)` wraps `mutation_table.drive_pool`
(which `main` resolves at call time) so that:
  1. every driver run's verdict is appended to `ckpt` (JSON lines, one write each, flushed) -- a green
     run is `{"k","s","hit":false}`, a kill also keeps rc, failed and seconds, which are all `pin_entry`
     reads of a kill run. The file sits under the comms tree, so the next heartbeat (every 5 min) pushes it.
  2. a (mutant, driver) pair already in `ckpt` is not run again: a green is replayed as green; a kill is
     replayed by planting `ScriptRun(rc, failed, seconds)` in `main`'s `kill_runs` (read from `drive`'s
     closure) -- only for a driver whose baseline is already in `verdicts.baseline`, since `pin_results`
     needs it; any other kill is simply driven again.
  3. once `time.time() + cost[driver] >= slice_end`, no new run starts: `drive` answers None (a timeout,
     which is never a kill, so no verdict reads it as a survivor), the pool drains in seconds, and
     `module_drain.py` discards the partial result and exits 75 so `box_run.sh` writes SLICE-END.
The checkpoint is valid only at the HEAD it was measured on (first line), and a torn last line is skipped.
"""
import hashlib
import json
import os
import threading
import time


def mkey(mut):
    h = hashlib.sha1((mut["old"] + "\0" + mut["new"]).encode()).hexdigest()[:12]
    return f"{mut['file']}:{mut['line']}:{mut['kind']}:{h}"


class Slice:
    def __init__(self, ckpt, head, slice_end, clock=time.time):
        self.ckpt, self.head, self.slice_end, self.clock = ckpt, head, slice_end, clock
        self.done = {}
        self.lock = threading.Lock()
        self.sliced = False
        self.replayed = 0
        self.fresh = 0
        self._load()

    def _load(self):
        if not self.ckpt or not os.path.exists(self.ckpt):
            self._write_header()
            return
        ok = False
        recs = []
        with open(self.ckpt) as fh:
            for n, line in enumerate(fh):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if n == 0:
                    ok = r.get("head") == self.head
                    continue
                recs.append(r)
        if not ok:
            os.replace(self.ckpt, self.ckpt + ".stale-head")
            self._write_header()
            return
        for r in recs:
            if "k" in r and "s" in r:
                self.done[(r["k"], r["s"])] = r

    def _write_header(self):
        if self.ckpt:
            os.makedirs(os.path.dirname(self.ckpt), exist_ok=True)
            with open(self.ckpt, "w") as fh:
                fh.write(json.dumps({"head": self.head}) + "\n")

    def _append(self, rec):
        if not self.ckpt:
            return
        with self.lock:
            with open(self.ckpt, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


def install(m, ckpt, head, slice_end, clock=time.time):
    st = Slice(ckpt, head, slice_end, clock)
    orig = m.drive_pool

    def drive_pool(pool, workers, cost, drive, settle=None, deadline=None, clock_=None, free=None, **kw):
        kr = oc = vd = None
        try:
            fv = drive.__code__.co_freevars
            cells = drive.__closure__
            kr = cells[fv.index("kill_runs")].cell_contents
            oc = cells[fv.index("outcomes")].cell_contents
            vd = cells[fv.index("verdicts")].cell_contents
        except (ValueError, AttributeError, TypeError):
            kr = oc = vd = None

        def wdrive(w, mut, s):
            k = mkey(mut)
            rec = st.done.get((k, s))
            if rec is not None:
                if rec["hit"] is False:
                    st.replayed += 1
                    if oc is not None:
                        oc[(id(mut), s)] = False
                    return False
                if (rec.get("rc") is not None and kr is not None and vd is not None
                        and s in getattr(vd, "baseline", {})):
                    st.replayed += 1
                    kr[(id(mut), s)] = m.ScriptRun(rec["rc"], rec["failed"], rec["seconds"])
                    if oc is not None:
                        oc[(id(mut), s)] = True
                    return True
            if st.slice_end and st.clock() + cost.get(s, 0.0) >= st.slice_end:
                st.sliced = True
                return None
            hit = drive(w, mut, s)
            if hit is not None:
                out = {"k": k, "s": s, "hit": bool(hit)}
                run = kr.get((id(mut), s)) if (hit and kr is not None) else None
                if run is not None:
                    out.update(rc=run.rc, failed=run.failed, seconds=run.seconds)
                st.fresh += 1
                st._append(out)
            return hit

        kw2 = dict(kw)
        if clock_ is not None:
            kw2["clock"] = clock_
        return orig(pool, workers, cost, wdrive, settle=settle, deadline=deadline, free=free, **kw2)

    m.drive_pool = drive_pool
    return st
