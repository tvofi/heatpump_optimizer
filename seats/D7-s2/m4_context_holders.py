"""D7.M4 -- what a holder of the old CoordinatorContext or of an old parameter record sees after a runtime write.

METRIC: per (coordinator scenario, set_thermal_parameters key): (a) fields of the held old context that moved,
  (b) live objects still referring to a superseded ThermalParameters/OptimizationConfig/EntryConfig, by owner,
  (c) fields of the live records that differ from what a fresh coordinator builds from the options the call saves.
  KEY: the live records' delivered field values.
COMMAND (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_context_holders.py [list]
EXPECT: see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU.
HOOKS: coordinator:HeatPumpOptimizerCoordinator.async_update_thermal_params, coordinator:CoordinatorContext.publish_config
PERTURBATION: --in-place replaces _publish_params by an in-place edit of the record: (a) must go up from 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, time, logging, asyncio, gc, copy, types
sys.path[:0] = ["tests", "custom_components"]
from dataclasses import fields
import golden
from harness import FakeEntry, FakeHass
from heatpump_optimizer import coordinator as C
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.entry_config import EntryConfig
logging.disable(logging.CRITICAL)
QUIET = {C.quiet_windows.CONF_QUIET_SILENT_WINDOWS: "01:00-02:00", C.quiet_windows.CONF_QUIET_OFF_WINDOWS: "03:00-04:00", C.quiet_windows.CONF_SILENT_MODE_FRACTION: 0.55}
KEYS = [*C._THERMAL_PARAM_FIELDS, *(k for k, _, _ in C._THERMAL_PARAM_CONVERSIONS), C.CONF_DHW_WINDOWS, "buffer_cooling_rate", *QUIET]
RECORDS = (ThermalParameters, OptimizationConfig, EntryConfig)


def value(coord, key):
    if key in QUIET: return QUIET[key]
    if key == C.CONF_DHW_WINDOWS: return "05:00-07:00"
    if key == "buffer_cooling_rate": return 0.9
    attr = C._THERMAL_PARAM_FIELDS.get(key) or next(a for k, a, _ in C._THERMAL_PARAM_CONVERSIONS if k == key)
    now = getattr(coord._thermal_params, attr)
    if isinstance(now, bool): return not now
    return round(float(now) * (0.95 if "temp" in key or "setpoint" in key or "min" in key or "max" in key else 1.2) or 1.0, 4)


def snap(o):
    if isinstance(o, EntryConfig): return dict(o)
    return {f.name: copy.deepcopy(getattr(o, f.name)) for f in fields(o)}


def owners(obj, skip, depth=0):
    out = set()
    for r in gc.get_referrers(obj):
        if id(r) in skip or isinstance(r, (types.FrameType, types.ModuleType)): continue
        if isinstance(r, dict) or isinstance(r, (list, tuple)) or type(r).__name__ in ("cell", "partial"):
            if depth < 4: out |= {f"{type(r).__name__}<{x}" for x in owners(r, skip | {id(r)}, depth + 1)}
        else:
            out.add(type(r).__module__.split(".")[-1] + "." + getattr(r, "__qualname__", type(r).__qualname__))
    return out


async def make(cfg):
    hass = FakeHass(); entry = FakeEntry(data=cfg)
    co = C.HeatPumpOptimizerCoordinator(hass, entry)
    for _ in range(30): await asyncio.sleep(0)
    async def refresh(*a, **k): return None
    co.async_request_refresh = refresh
    return co, entry


async def cell(cfg, key):
    co, entry = await make(cfg)
    old = co._ctx; recs = {t: getattr(old, n) for t, n in zip(RECORDS, ("_thermal_params", "_opt_config", "_config"))}
    before = {t: snap(r) for t, r in recs.items()}; val = value(co, key)
    await co.async_update_thermal_params({key: val})
    moved = [f"{t.__name__}.{k}" for t, r in recs.items() for k, v in snap(r).items() if v != before[t][k]]
    live = {t: getattr(co._ctx, n) for t, n in zip(RECORDS, ("_thermal_params", "_opt_config", "_config"))}
    if co._thermal_model.params is not co._ctx._thermal_params: moved.append("model.params split from the context")
    stale = set()
    for t in RECORDS:
        if recs[t] is live[t]: continue
        stale |= {f"{t.__name__}@{o}" for o in owners(recs[t], {id(recs), id(old), id(old.__dict__), id(live)})}
    base, _ = await make(cfg); fresh, _ = await make({**cfg, key: val})
    diff = []
    for t, n in zip(RECORDS, ("_thermal_params", "_opt_config", "_config")):
        a, b, z = snap(live[t]), snap(getattr(fresh._ctx, n)), snap(getattr(base._ctx, n))
        diff += [f"{t.__name__}.{k}: live {a.get(k)!r} reload {b.get(k)!r}"[:160] for k in b if a.get(k) != b[k] and not (t is EntryConfig and key not in QUIET)]
    for c in (co, base, fresh):
        try: await c.async_shutdown()
        except Exception: pass
    return {"key": key, "value": val, "old_moved": moved, "stale": sorted(stale), "vs_reload": diff}


async def target_cell(cfg):
    """The other runtime writer, publish_config: a new target after the startup loads ran."""
    co, _ = await make(cfg); old = co._ctx; rec = old._opt_config; before = snap(rec)
    C.CoordinatorContext.publish_config(C._ctx_of(co), co, target_temp=19.5)
    held = {o for o in owners(rec, {id(old), id(old.__dict__)}) if "coroutine" not in o}
    out = snap(rec) == before and co._ctx._opt_config.target_temp == 19.5, sorted(held)
    await co.async_shutdown(); return out


def main():
    if "list" in sys.argv:
        print("\n".join(f"holder:{n}:{k}" for n in golden.coordinator_scenarios() for k in KEYS)); return
    if "--in-place" in sys.argv:
        def edit(coord, /, **f):
            for k, v in f.items(): object.__setattr__(coord._thermal_params, k, v)
            coord._thermal_model.params = coord._thermal_params
        C._publish_params = edit
    t0, c0 = time.process_time(), time.thread_time(); n = moved = 0; stale = {}; diff = {}
    for name, cfg in golden.coordinator_scenarios().items():
        for key in KEYS:
            try: r = asyncio.run(cell(cfg, key))
            except Exception as e: print("ERROR", name, key, repr(e)[:200]); continue
            n += 1; moved += bool(r["old_moved"])
            for s in r["stale"]: stale.setdefault(s, set()).add(key)
            if r["vs_reload"]: diff.setdefault((key, tuple(r["vs_reload"])), []).append(name)
    print(f"RESULT cells={n} count"); print(f"RESULT cells_old_context_moved={moved} count")
    print(f"RESULT stale_holder_kinds={len(stale)} count")
    for s, k in stale.items(): print("  stale", s, len(k), "keys")
    print(f"RESULT keys_live_unlike_reload={len({k for k, _ in diff})} count")
    for (k, d), names in diff.items(): print("  differs", k, names, d)
    for name, cfg in golden.coordinator_scenarios().items():
        ok, held = asyncio.run(target_cell(cfg)); print(f"RESULT target_write_{name}_old_record_kept={int(ok)} bool"); print("   still held by", held)
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
