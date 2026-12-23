"""D1 step 2 perturbation: every store written by a clock AHEAD of the one that reads it back, across a restart.

Metric (per store): ahead_after = stamps in the store's persisted document that still lie beyond the
reader's clock after a restart and K refreshes (the reader clock advancing 30 min per refresh):
  ISO instants beyond now + the store's lead + the field's declared ahead_h (counted by the
  production rule itself, ``store._bound_instants``'s ``hits``), epoch-second numbers beyond now,
  and room-history row times (epoch minutes) beyond now. Arm: every stamp of the healthy seed moved
  DELTA later (the writer's clock ran DELTA ahead). Control: the seed as written (DELTA = 0).
Also: room_history_rows_closed = rows the room-history ring holds for the reader's K-refresh window
(``room_record`` via the cycle); key: the live ring's ``times`` (room_record.record_of), not the seed.
  cycles_failed = refreshes with last_update_success False.

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/clock_ahead.py [--delta-h 48] [--k 8]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: see RESULT lines; the property holds
where arm ahead_after equals control ahead_after and arm rows_closed equals control.
Instrumented: store:QuarantiningStore.async_load (_bound_instants), room_record:_load / async_note_cycle,
fault_log:loaded, coordinator:_async_update_data via async_refresh.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import argparse  # noqa: E402
import asyncio  # noqa: E402
import json  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

import store_fuzz as f  # noqa: E402  (sets the zone, freezes the clock, real-loop hass, config)
from homeassistant.util import dt as dt_util  # noqa: E402
from homeassistant.helpers import storage as S  # noqa: E402
from heatpump_optimizer import fault_log, store as st  # noqa: E402
from harness import FakeEntry, ha_setup_entry, ha_stop  # noqa: E402

# Home Assistant has one clock: fault_log reads the wall clock directly, the stub freezes dt_util only.
fault_log._now_s = lambda: int(dt_util.now().timestamp())

LEADS: dict[str, object] = {}
_orig_init = st.QuarantiningStore.__init__


def _init(self, hass, version, key, *a, **kw):
    _orig_init(self, hass, version, key, *a, **kw)
    LEADS[key] = (self._lead, self._naive_zone)


st.QuarantiningStore.__init__ = _init

EPOCH_S = (1.6e9, 2.2e9)


def _is_instant(v):
    return isinstance(v, str) and len(v) >= 16 and v[10:11] in ("T", " ")


def shift(doc, delta: timedelta, name: str):
    """The document a writer whose clock ran ``delta`` ahead would have written."""
    if isinstance(doc, dict):
        out = {}
        for k, v in doc.items():
            if name == "room_history" and k == "times" and isinstance(v, str) and v:
                m = int(delta.total_seconds() // 60)
                out[k] = ",".join(str(int(t) + m) for t in v.split(","))
            else:
                out[k] = shift(v, delta, name)
        return out
    if isinstance(doc, list):
        return [shift(v, delta, name) for v in doc]
    if _is_instant(doc):
        try:
            return (datetime.fromisoformat(doc) + delta).isoformat()
        except ValueError:
            return doc
    if isinstance(doc, (int, float)) and not isinstance(doc, bool) and EPOCH_S[0] <= doc <= EPOCH_S[1]:
        return type(doc)(doc + delta.total_seconds())
    return doc


def _stamps(doc, name, out):
    """Every stamp of ``doc`` as an epoch second (ISO instants, epoch numbers, ring minutes)."""
    if isinstance(doc, dict):
        for k, v in doc.items():
            if name == "room_history" and k == "times" and isinstance(v, str) and v:
                out += [int(t) * 60 for t in v.split(",")]
            else:
                _stamps(v, name, out)
    elif isinstance(doc, list):
        for v in doc:
            _stamps(v, name, out)
    elif _is_instant(doc):
        try:
            w = datetime.fromisoformat(doc)
            out.append((w if w.tzinfo else w.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)).timestamp())
        except ValueError:
            pass
    elif isinstance(doc, (int, float)) and not isinstance(doc, bool) and EPOCH_S[0] <= doc <= EPOCH_S[1]:
        out.append(float(doc))
    return out


def writer_offset(doc, name, delta):
    """How far a writer whose clock read NOW + delta at its last save moved this document's stamps:
    its newest stamp at or before NOW becomes NOW + delta (never less than delta)."""
    past = [t for t in _stamps(doc, name, []) if t <= f.NOW.timestamp()]
    if not past or delta.total_seconds() == 0:
        return delta
    return max(delta, timedelta(seconds=f.NOW.timestamp() + delta.total_seconds() - max(past)))


def _epoch_ahead(doc, now_s, path=()):
    out = []
    if isinstance(doc, dict):
        for k, v in doc.items():
            out += _epoch_ahead(v, now_s, path + (k,))
    elif isinstance(doc, list):
        for i, v in enumerate(doc):
            out += _epoch_ahead(v, now_s, path + (i,))
    elif isinstance(doc, (int, float)) and not isinstance(doc, bool) and EPOCH_S[0] <= doc <= EPOCH_S[1] and doc > now_s:
        out.append("/".join(map(str, path)))
    return out


def ahead_paths(key, text, now):
    doc = json.loads(text)
    name = f.fb._disk_store_name(key)
    lead, zone = LEADS.get(key, (timedelta(0), None))
    out = []
    if lead is not None:
        hits: list[str] = []
        node = st._tries().get(st.store_name(key) or "", {})
        st._bound_instants(doc, dt_util.as_utc(now) + lead, key, zone, hits, (), node)
        out += ["iso:" + h for h in hits]
    out += ["epoch:" + p for p in _epoch_ahead(doc, now.timestamp())]
    if name == "room_history" and isinstance(doc, dict) and doc.get("times"):
        now_min = int(now.timestamp()) // 60
        out += [f"times:{t}" for t in doc["times"].split(",") if int(t) > now_min]
    return out


async def _boot_k(k):
    hass = f.LoopHass()
    for eid, state in f.STATES.items():
        hass.states.set(eid, state)
    entry = FakeEntry(data=f.CFG, options=f.OPTIONS)
    fails = 0
    f.PHASE["name"] = "b1:setup"
    await ha_setup_entry(f.integ, hass, entry)
    await f._drain(hass)
    coord = entry.runtime_data
    for i in range(k):
        dt_util.freeze(f.NOW + timedelta(minutes=30 * (i + 1)))
        f.PHASE["name"] = f"b1:c{i + 1}"
        await coord.async_refresh()
        fails += not coord.last_update_success
        await f._drain(hass)
    from heatpump_optimizer import room_record
    rec = room_record.record_of(coord)
    ring = list(rec.history.times) if rec is not None else None
    ha_stop(hass)
    await f._drain(hass, 5.0)
    return fails, ring


def run_arm(seed, delta, k):
    S._DISK.clear()
    S._VERSIONS.clear()
    st._NEWER_ON_DISK.clear()
    f.FENCED.clear()
    for key, doc in seed.items():
        name = f.fb._disk_store_name(key)
        S._DISK[key] = json.dumps(shift(doc, writer_offset(doc, name, delta), name))
    rh_key = next(k_ for k_ in seed if k_.endswith("_room_history"))
    rows_before = len(json.loads(S._DISK[rh_key])["times"].split(","))
    dt_util.freeze(f.NOW)
    f.POOL["pool"] = ThreadPoolExecutor(2)
    f.SOLVE["real"] = True
    try:
        fails, ring = asyncio.run(_boot_k(k))
    finally:
        f.POOL["pool"].shutdown(wait=False)
    end = f.NOW + timedelta(minutes=30 * k)
    ahead = {f.fb._disk_store_name(key): ahead_paths(key, text, end) for key, text in S._DISK.items()}
    # In memory: the ring persists every SAVE_EVERY_ROWS closed rows, so K refreshes may not reach disk.
    now_min, end_min = int(f.NOW.timestamp()) // 60, int(end.timestamp()) // 60
    rows_after = sum(now_min <= t <= end_min for t in ring) if ring is not None else -1
    rows_before = 0
    dt_util.freeze(f.NOW)
    return {"ahead": ahead, "rows_closed": rows_after - rows_before, "fails": fails,
            "fenced": list(f.FENCED)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delta-h", type=float, default=48.0)
    ap.add_argument("--k", type=int, default=8)
    a = ap.parse_args()
    seed = f.seed_disk()
    ctrl = run_arm(seed, timedelta(0), a.k)
    arm = run_arm(seed, timedelta(hours=a.delta_h), a.k)
    names = sorted(set(ctrl["ahead"]) | set(arm["ahead"]))
    worse = 0
    for n in names:
        c, m = ctrl["ahead"].get(n, []), arm["ahead"].get(n, [])
        extra = sorted(set(m) - set(c))
        worse += bool(extra)
        print(f"RESULT {n}.ahead_after_control={len(c)} count")
        print(f"RESULT {n}.ahead_after_arm={len(m)} count  # extra={extra[:6]}")
    print(f"RESULT stores_with_ahead_stamp_surviving={worse} count")
    print(f"RESULT room_history_rows_closed_control={ctrl['rows_closed']} count")
    print(f"RESULT room_history_rows_closed_arm={arm['rows_closed']} count")
    print(f"RESULT cycles_failed_control={ctrl['fails']} count")
    print(f"RESULT cycles_failed_arm={arm['fails']} count")
    print(f"RESULT fenced_control={len(ctrl['fenced'])} count  # {ctrl['fenced'][:3]}")
    print(f"RESULT fenced_arm={len(arm['fenced'])} count  # {arm['fenced'][:3]}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
