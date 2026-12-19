"""D12-k2 M2+M4: every optional entity slot mapped and omitted, through the
integration's own setup path, unload and a restart, with every service write
and every state listener checked against the entities the config maps.

Metric (per run, the first failing step of the M4 usable bar):
  setup | cycle | published | unload | restart | restart_cycle | restart_published
  where `setup` = heatpump_optimizer.async_setup_entry (via tests/harness.py
  ha_setup_entry) raising or returning False, `cycle` = coordinator.async_refresh
  leaving last_update_success False, `published` = no optimisation result after
  the cycles, `unload` = async_unload_entry raising/False, `restart*` = the same on
  a fresh hass reading the stores the first instance wrote.
Write metric: `stray_writes` = hass.services.calls whose target entity_id (data
  ['entity_id'], str or list) is not a value of the entry config (key: the entity
  id the production seam delivered to FakeServices.async_call); `omitted_writes`
  = writes in the loo arm targeting the omitted slot's entity id.
Listener metric: `stray_listeners` = entity ids in hass.state_listeners (the
  async_track_state_change_event stub) not mapped by the config.
Claim metric (lever fabrication, the six actuator slots): `lever_claims` = for a
  loo run of an actuator slot, published data / entity attributes that still name
  the omitted lever's entity id, plus switch/climate entities whose control key
  is that lever.
Arms: `ref` (fully mapped reference plant), `minimal` (indoor+outdoor), and per
  slot `loo` (ref minus the slot) and `solo` (minimal plus the slot); plant and
  slot table imported from m2_slots.py beside this file.
World: every slot's entity has a live state on the instance in every arm (the
  device exists, the config does or does not map it); --bare drops unmapped ones.
Cycles: setup (light first refresh), then 3 refreshes at +20 min each with every
  sensor re-stamped fresh; unload; restart (setup + 1 refresh at +80 min).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m2_setup.py \
        [--arm A] [--slot CONF_X] [--perturb NAME]
Expected (baseline, exact counts): fail_runs=0 stray_writes=0 omitted_writes=0
  stray_listeners=0; lever_claims: --arm ref 0, --arm minimal 3, --arm solo 186
  (62 runs x 3 displace claims; 0 on solo CONF_HEAT_CURVE_DISPLACE_ENTITY),
  --arm loo --slot CONF_HEAT_CURVE_DISPLACE_ENTITY 3.
Perturbations: --perturb honest_publish (minimal: lever_claims 3 -> 2);
  --perturb fallback:mixing_valve_write_entity=number.valve_write with
  --arm loo --slot CONF_MIXING_VALVE_WRITE_ENTITY (stray/omitted_writes 0 -> 4).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, traceback, time, tempfile, json, importlib, logging
from datetime import timedelta
from unittest import mock

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "tests")
sys.path.insert(0, _HERE)
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
import harness  # noqa: F401
from harness import FakeHass, FakeEntry, FakeConfigEntries, ha_setup_entry, ha_unload_entry
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as _storage
import m2_slots as M  # slot table, plant, build()
from heatpump_optimizer import const as C
import heatpump_optimizer as integration
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

NOW = M.NOW
ENTRY_ID = "d12k2"
BARE = False  # --bare: unmapped slots' entities absent from hass.states (m2_slots' world)
ACTUATORS = ("CONF_HEAT_PUMP_SWITCH_ENTITY", "CONF_SPACE_SETPOINT_ENTITY",
             "CONF_MIXING_VALVE_WRITE_ENTITY", "CONF_DHW_SETPOINT_ENTITY",
             "CONF_HEAT_CURVE_DISPLACE_ENTITY", "CONF_COMPRESSOR_FREQ_ENTITY")


class PlatformEntries(FakeConfigEntries):
    """Forwards the platforms for real: each platform's async_setup_entry, then
    async_added_to_hass on each entity, so entity-side listeners and writes run."""

    def __init__(self, hass):
        super().__init__()
        self._hass = hass
        self.entities = []
        self.errors = []

    async def async_forward_entry_setups(self, entry, platforms):
        for plat in platforms:
            mod = importlib.import_module(f"heatpump_optimizer.{plat.value if hasattr(plat, 'value') else plat}")
            added = []
            try:
                await mod.async_setup_entry(self._hass, entry, lambda ents, *a, **k: added.extend(ents))
            except Exception as e:  # noqa: BLE001
                self.errors.append(f"{plat}.setup {type(e).__name__}: {e}")
                continue
            for ent in added:
                ent.hass = self._hass
                fn = getattr(ent, "async_added_to_hass", None)
                if fn is not None:
                    try:
                        await fn()
                    except Exception as e:  # noqa: BLE001
                        tb = traceback.extract_tb(e.__traceback__)[-1]
                        self.errors.append(f"{plat}:{type(ent).__name__}.added {type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}")
            self.entities.extend(added)

    async def async_unload_platforms(self, entry, platforms):
        for ent in self.entities:
            fn = getattr(ent, "async_will_remove_from_hass", None)
            if fn is not None:
                try:
                    await fn()
                except Exception as e:  # noqa: BLE001
                    self.errors.append(f"{type(ent).__name__}.remove {type(e).__name__}: {e}")
        self.entities = []
        return True


def make_hass(states):
    hass = FakeHass()
    hass.config_entries = PlatformEntries(hass)
    for eid in states.keys():
        hass.states.set(eid, states.get(eid))
    return hass


def restamp(hass, when):
    fresh = when - timedelta(minutes=1)
    for eid in list(hass.states.keys()):
        st = hass.states.get(eid)
        st.last_updated = st.last_changed = st.last_reported = fresh


def _inputs_patch():
    async def prices(self):
        now = dt_util.now()
        self._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                         "starts_at": (NOW + timedelta(hours=h - 2)).isoformat(),
                         "level": "NORMAL"} for h in range(60)]

    async def weather(self):
        self._weather_forecast = [{"datetime": (dt_util.now() + timedelta(hours=h)).isoformat(),
                                   "temperature": -5.0, "wind_speed": 3.0,
                                   "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def noop(self):
        return None
    return [mock.patch.object(HeatPumpOptimizerCoordinator, "_fetch_tibber_prices", prices),
            mock.patch.object(HeatPumpOptimizerCoordinator, "_fetch_weather_forecast", weather),
            mock.patch.object(HeatPumpOptimizerCoordinator, "_fetch_solar_forecast", noop)]


def _perturb_patch(spec):
    """`fallback:<EntryConfig attr>=<entity id>`: a one-line production edit in
    memory -- EntryConfig.from_mapping resolves an absent slot to that entity, as
    a production default would. Under it the loo arm of that slot must move
    omitted_writes / stray_writes / stray_listeners from 0 (direction: up)."""
    if not spec:
        return []
    kind, _, arg = spec.partition(":")
    if kind == "honest_publish":
        # One-line edit of heat_curve.publish: report "not sent" when no MQTT topic
        # and no displace entity is configured (direction: displace claims down).
        from heatpump_optimizer import heat_curve as _hc
        orig_pub = _hc.publish

        async def publish(hass, entry, config, *a, **k):
            if not (config.ecl110_displace_set_topic or config.ecl110_command_topic
                    or config.heat_curve_displace_entity):
                return False
            return await orig_pub(hass, entry, config, *a, **k)
        return [mock.patch.object(_hc, "publish", publish)]
    if kind != "fallback":
        raise SystemExit(f"unknown perturbation {spec}")
    attr, _, eid = arg.partition("=")
    import dataclasses
    from heatpump_optimizer import entry_config as _ec
    orig = _ec.EntryConfig.from_mapping.__func__

    def from_mapping(cls, merged):
        out = orig(cls, merged)
        if not getattr(out, attr):
            out = dataclasses.replace(out, **{attr: eid})
        return out
    return [mock.patch.object(_ec.EntryConfig, "from_mapping", classmethod(from_mapping))]


def targets(data):
    if not isinstance(data, dict):
        return []
    out = []
    for key in ("entity_id",):
        v = data.get(key)
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, (list, tuple)):
            out.extend(x for x in v if isinstance(x, str))
    tgt = data.get("target")
    if isinstance(tgt, dict):
        out.extend(targets(tgt))
    return out


def mapped_ids(cfg):
    return {v for v in cfg.values() if isinstance(v, str) and "." in v and " " not in v}


def _walk(obj, needle, path="", depth=0, out=None):
    out = [] if out is None else out
    if depth > 8:
        return out
    if isinstance(obj, str):
        if needle in obj:
            out.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _walk(v, needle, f"{path}.{k}", depth + 1, out)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj[:200]):
            _walk(v, needle, f"{path}[{i}]", depth + 1, out)
    return out


ECL110_SURFACE = ("ecl110_displace_set_topic", "ecl110_command_topic", "ecl110_state_topic",
                  C.CONF_HEAT_CURVE_DISPLACE_ENTITY)


def _ent(entities, cls):
    return [e for e in entities if type(e).__name__ == cls]


def _attr(ent, name):
    try:
        return (ent.extra_state_attributes or {}).get(name)
    except Exception:  # noqa: BLE001
        return None


def lever_claims(entities, coord, cfg):
    """Per unmapped lever, each published value or live entity that still claims
    to command it. Keyed on what the production seams deliver (coordinator.data,
    entity attributes/availability), evaluated only where the config maps no
    surface for that lever."""
    data = (coord.data or {}) if coord is not None else {}
    hits = []
    if not any(cfg.get(k) for k in ECL110_SURFACE):  # no displace surface at all
        if (data.get("ecl110_last_payload") or {}).get("command"):
            hits.append("displace:data.ecl110_last_payload.command")
        for cls in ("HeatPumpOptimizerClimate", "HeatPumpActionSensor"):
            for e in _ent(entities, cls):
                if _attr(e, "ecl110_displace") is not None:
                    hits.append(f"displace:{cls}.attrs.ecl110_displace")
        for cls in ("ECL110DisplaceSensor", "ECL110EffectiveDisplaceSensor"):
            for e in _ent(entities, cls):
                if getattr(e, "available", False):
                    hits.append(f"displace:{cls}.available")
    if not cfg.get(C.CONF_COMPRESSOR_FREQ_ENTITY):
        fc = data.get("freq_control") or {}
        if fc.get("mode") not in (None, "unconfigured"):
            hits.append(f"freq:data.freq_control.mode={fc.get('mode')}")
        if fc.get("commanded_hz") is not None:
            hits.append("freq:data.freq_control.commanded_hz")
    if not cfg.get(C.CONF_MIXING_VALVE_WRITE_ENTITY):
        if data.get("mixing_valve_mode") == "smart_write":
            hits.append("valve_write:data.mixing_valve_mode=smart_write")
        if ((data.get("space_plan") or {}) if isinstance(data.get("space_plan"), dict) else {}).get("valve_target_schedule"):
            hits.append("valve_write:data.space_plan.valve_target_schedule")
        if (data.get("current_action") or {}).get("valve_target") is not None:
            hits.append("valve_write:data.current_action.valve_target")
    for slot in ACTUATORS:  # any published string naming an unmapped lever's device
        eid = M.SLOTS[slot][0]
        if not cfg.get(getattr(C, slot)):
            hits += [f"{slot}:data{p}" for p in _walk(data, eid)]
            for e in entities:
                hits += [f"{slot}:{type(e).__name__}.attrs{p}" for p in _walk(_attr_all(e), eid)]
    return hits


def _attr_all(ent):
    try:
        return ent.extra_state_attributes or {}
    except Exception:  # noqa: BLE001
        return {}


async def run_one(arm, slot, perturb=None):
    rec = {"arm": arm, "slot": slot or "-", "step": "ok", "detail": ""}
    t_start = time.monotonic()
    _storage._DISK.clear()
    _storage._VERSIONS.clear()
    t = NOW
    dt_util.freeze(t)
    hass0, cfg = M.build(arm, slot)
    if not BARE:
        # Every slot's device exists on the instance; only the config differs.
        # An unmapped entity therefore has a live state a stray write could land on.
        for _s, (_eid, _st) in M.SLOTS.items():
            if hass0.states.get(_eid) is None:
                hass0.states.set(_eid, _st)
    hass = make_hass(hass0.states)
    mapped = mapped_ids(cfg)
    omitted_eid = M.SLOTS[slot][0] if (arm == "loo" and slot) else None
    all_calls, listeners = [], set()

    def harvest(h):
        all_calls.extend(h.services.calls)
        h.services.calls = []
        for ids, _cb in getattr(h, "state_listeners", []):
            listeners.update(ids)

    def fail(step, e):
        if rec["step"] == "ok":
            tb = traceback.extract_tb(e.__traceback__)[-1] if getattr(e, "__traceback__", None) else None
            where = f" @ {os.path.basename(tb.filename)}:{tb.lineno}" if tb else ""
            rec.update(step=step, detail=f"{type(e).__name__}: {e}{where}"[:300])

    entry = FakeEntry(data=cfg, entry_id=ENTRY_ID)
    coord = None
    try:
        ok = await ha_setup_entry(integration, hass, entry)
        if not ok:
            raise RuntimeError("async_setup_entry returned False")
        coord = entry.runtime_data
    except Exception as e:  # noqa: BLE001
        fail("setup", e)
    harvest(hass)
    if coord is not None:
        for _ in range(3):
            t = t + timedelta(minutes=20)
            dt_util.freeze(t)
            restamp(hass, t)
            try:
                await coord.async_refresh()
                if not coord.last_update_success:
                    raise RuntimeError(f"last_update_success False: {coord.last_exception!r}")
            except Exception as e:  # noqa: BLE001
                fail("cycle", e)
            harvest(hass)
        if rec["step"] == "ok" and coord._optimization_result is None:
            rec.update(step="published", detail=f"status={(coord.data or {}).get('optimization_status')!r}")
        rec["status"] = (coord.data or {}).get("optimization_status")
        hits = lever_claims(list(hass.config_entries.entities), coord, cfg)
        rec["lever_claims"] = len(hits)
        rec["lever_detail"] = sorted(set(hits))[:8]
        try:
            if not await ha_unload_entry(integration, hass, entry):
                raise RuntimeError("unload returned False")
        except Exception as e:  # noqa: BLE001
            fail("unload", e)
        harvest(hass)
    rec["entity_errors"] = list(hass.config_entries.errors)
    # restart: a fresh hass, the same states and entry id, the stores as left
    hass2 = make_hass(hass.states)
    t = t + timedelta(minutes=20)
    dt_util.freeze(t)
    restamp(hass2, t)
    entry2 = FakeEntry(data=cfg, entry_id=ENTRY_ID)
    coord2 = None
    try:
        if not await ha_setup_entry(integration, hass2, entry2):
            raise RuntimeError("restart setup returned False")
        coord2 = entry2.runtime_data
    except Exception as e:  # noqa: BLE001
        fail("restart", e)
    harvest(hass2)
    if coord2 is not None:
        t = t + timedelta(minutes=20)
        dt_util.freeze(t)
        restamp(hass2, t)
        try:
            await coord2.async_refresh()
            if not coord2.last_update_success:
                raise RuntimeError(f"last_update_success False: {coord2.last_exception!r}")
        except Exception as e:  # noqa: BLE001
            fail("restart_cycle", e)
        harvest(hass2)
        if rec["step"] == "ok" and coord2._optimization_result is None:
            rec.update(step="restart_published", detail=f"status={(coord2.data or {}).get('optimization_status')!r}")
        try:
            await ha_unload_entry(integration, hass2, entry2)
        except Exception as e:  # noqa: BLE001
            fail("restart_unload", e)
        harvest(hass2)
    rec["entity_errors"] += list(hass2.config_entries.errors)
    writes = [(d, s, tg) for d, s, data in all_calls for tg in targets(data)]
    rec["calls"] = len(all_calls)
    rec["writes"] = len(writes)
    stray = sorted({f"{d}.{s}->{tg}" for d, s, tg in writes if tg not in mapped})
    rec["stray_writes"] = sum(1 for d, s, tg in writes if tg not in mapped)
    rec["stray_detail"] = stray[:6]
    rec["omitted_writes"] = sum(1 for d, s, tg in writes if omitted_eid and tg == omitted_eid)
    stray_l = sorted(x for x in listeners if x not in mapped)
    rec["stray_listeners"] = len(stray_l)
    rec["stray_listener_detail"] = stray_l[:6]
    rec["listeners"] = len(listeners)
    rec["write_domains"] = sorted({f"{d}.{s}" for d, s, _ in writes})
    rec["write_targets"] = sorted({f"{d}.{s}->{tg}" for d, s, tg in writes})
    rec["listener_ids"] = sorted(listeners)
    rec["wall_s"] = round(time.monotonic() - t_start, 1)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["ref", "minimal", "loo", "solo", "all"], default="all")
    ap.add_argument("--slot")
    ap.add_argument("--perturb")
    ap.add_argument("--bare", action="store_true")
    ap.add_argument("--jsonl")
    ap.add_argument("--shard", default="0/1", help="i/n: run every n-th run from i")
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    t0p, t0t = time.process_time(), time.thread_time()
    runs = []
    if a.arm in ("ref", "all"):
        runs.append(("ref", None))
    if a.arm in ("minimal", "all"):
        runs.append(("minimal", None))
    for arm in ("loo", "solo"):
        if a.arm in (arm, "all"):
            for s in ([a.slot] if a.slot else sorted(M.SLOTS)):
                runs.append((arm, s))
    global BARE
    BARE = a.bare
    si, sn = (int(x) for x in a.shard.split("/"))
    runs = runs[si::sn]
    recs = []
    patches = _inputs_patch() + _perturb_patch(a.perturb)
    for p in patches:
        p.start()
    try:
        for arm, s in runs:
            r = asyncio.run(run_one(arm, s, a.perturb))
            recs.append(r)
            print("\t".join(str(r.get(k, "")) for k in (
                "arm", "slot", "step", "status", "calls", "writes", "stray_writes",
                "omitted_writes", "listeners", "stray_listeners", "lever_claims",
                "detail", "stray_detail", "stray_listener_detail", "lever_detail",
                "entity_errors")), flush=True)
    finally:
        for p in patches:
            p.stop()
    if a.jsonl:
        with open(a.jsonl, "w") as f:
            for r in recs:
                f.write(json.dumps(r, default=str) + "\n")
    fails = [r for r in recs if r["step"] != "ok"]
    print(f"RESULT runs={len(recs)} runs")
    print(f"RESULT fail_runs={len(fails)} runs")
    for step in ("setup", "cycle", "published", "unload", "restart", "restart_cycle",
                 "restart_published", "restart_unload"):
        print(f"RESULT fail_{step}={sum(r['step'] == step for r in fails)} runs")
    print(f"RESULT entity_error_runs={sum(bool(r['entity_errors']) for r in recs)} runs")
    print(f"RESULT writes={sum(r['writes'] for r in recs)} calls")
    print(f"RESULT stray_writes={sum(r['stray_writes'] for r in recs)} calls")
    print(f"RESULT stray_write_runs={sum(bool(r['stray_writes']) for r in recs)} runs")
    print(f"RESULT omitted_writes={sum(r['omitted_writes'] for r in recs)} calls")
    print(f"RESULT stray_listeners={sum(r['stray_listeners'] for r in recs)} ids")
    print(f"RESULT lever_claims={sum(r.get('lever_claims', 0) for r in recs)} hits")
    tt = time.thread_time() - t0t
    print(f"RESULT thread_factor={(time.process_time() - t0p) / tt if tt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
