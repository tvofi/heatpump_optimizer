"""verify-D10-2: D10-s2-01, -02, -71, -72 against REAL Home Assistant's issue registry (no hastub).
Metrics: (01) active rows in the registry after release+async_remove_entry AND a save/reload (restart);
(71) households' notices lost when two entries hold one id, per distinct id, and after repairs.py's clear;
(72) whether the user's Ignore survives a reload (unload+re-raise) against a restart, per notice kind.
Run from the repo root, in a venv with homeassistant (tests/requirements-typing.txt) and scipy:
  PYTHONPATH=custom_components <venv>/bin/python $HOME/verify-D10-2/v_repairs_realha.py
All persistent=True sites but solve_worker_fallback, which the unload clears itself.
Expected: exact counts. Baseline: the tree as it stands. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, logging, sys, tempfile, time, types
P0, T0 = time.process_time(), time.thread_time()
sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from homeassistant.core import HomeAssistant
from homeassistant import config_entries as ce
from homeassistant.helpers import issue_registry as ir, entity_registry as er, device_registry as dr, area_registry as ar
import heatpump_optimizer as integ
from heatpump_optimizer import issues, coordinator as cm, fault_hold
D = "heatpump_optimizer"

def entry(eid, title):
    import inspect
    kw = dict(version=1, minor_version=1, domain=D, title=title, data={}, options={}, source="user",
              unique_id=eid, entry_id=eid, discovery_keys=types.MappingProxyType({}), subentries_data=(), state=ce.ConfigEntryState.LOADED)
    ok = inspect.signature(ce.ConfigEntry.__init__).parameters
    return ce.ConfigEntry(**{k: v for k, v in kw.items() if k in ok})

async def boot(path=None):
    hass = HomeAssistant(path or tempfile.mkdtemp(prefix="vd10-"))
    hass.config_entries = ce.ConfigEntries(hass, {})
    await hass.config_entries.async_initialize()
    await ir.async_load(hass)
    return hass

def active(hass): return sorted(i for (d, i), x in ir.async_get(hass).issues.items() if d == D and x.active)
async def save(hass):
    r = ir.async_get(hass); await r._store.async_save(r._data_to_save())

PERSIST = ("solve_failures","cop_degradation","freq_watchdog","dhw_legionella_unreachable","dhw_legionella_unverified","grid_fee_sign","accuracy_drift","dhw_disinfection_switch_lost_switch.x")
async def removal(clear=False):
    hass = await boot(); e = entry("gone","Gone")
    hass.config_entries._entries[e.entry_id] = e
    for i in PERSIST: issues.set_issue(hass, i, True, persistent=True, entry_id=e.entry_id)
    issues.set_issue(hass, "price_feed_stale", True, entry_id=e.entry_id, placeholders={"error":"x"})
    before = active(hass)
    cm._clear_worker_fallback(hass, e.entry_id); issues.release(hass, e.entry_id)   # what _release_registrations runs
    unl = active(hass)
    del hass.config_entries._entries[e.entry_id]
    try: await integ.async_remove_entry(hass, e); err = "ok"
    except Exception as x: err = f"{type(x).__name__}: {x}"
    ir.async_get(hass).async_clear_config_entry(e.entry_id)     # real HA does this itself on removal (config_entries.py:2449)
    if clear:
        for i in PERSIST: issues.clear_issue(hass, i, e.entry_id)
    after = active(hass); await save(hass)
    h2 = await boot(hass.config.config_dir)
    res = before, unl, after, active(h2), err
    await hass.async_stop(force=True); await h2.async_stop(force=True)
    return res

async def two_entries():
    hass = await boot(); out = {}
    for eid, who in (("A","pump A"),("B","pump B")):
        issues.set_issue(hass, "price_feed_stale", True, entry_id=eid, placeholders={"error": who})
    rows = [x for (d,i),x in ir.async_get(hass).issues.items() if d == D]
    out["rows_for_two"] = len(rows); out["shown"] = rows[0].translation_placeholders["error"]
    issues.clear_issue(hass, "price_feed_stale", "B")
    out["after_B_recovers"] = [x.translation_placeholders["error"] for x in ir.async_get(hass).issues.values()]
    for eid in "AB":
        issues.set_issue(hass, "dhw_setpoint_mismatch", True, fixable=True, entry_id=eid, placeholders={"entity":eid}, data={"entity_id":eid})
    issues.clear_issue(hass, "dhw_setpoint_mismatch")          # repairs.py:74, after A's Fix
    out["setpoint_rows_after_fix"] = sum(i == "dhw_setpoint_mismatch" for _, i in ir.async_get(hass).issues)
    issues.set_issue(hass, "dhw_setpoint_mismatch", True, fixable=True, entry_id="B", placeholders={"entity":"B"}, data={"entity_id":"B"})
    out["setpoint_rows_next_B_cycle"] = sum(i == "dhw_setpoint_mismatch" for _, i in ir.async_get(hass).issues)
    await hass.async_stop(force=True); return out

async def ignore():
    out = {}
    for kind, pers in (("price_feed_stale", False), ("solve_failures", True)):
        for how in ("reload", "restart"):
            hass = await boot(); mk = lambda h: issues.set_issue(h, kind, True, persistent=pers, entry_id="A", placeholders={"error":"x"})
            mk(hass); ir.async_ignore_issue(hass, D, kind, True)
            if how == "reload": issues.release(hass, "A"); h = hass
            else: await save(hass); h = await boot(hass.config.config_dir)
            mk(h); out[f"{kind}:{how}"] = ir.async_get(h).async_get_issue(D, kind).dismissed_version is not None
            await hass.async_stop(force=True)
    return out

async def main():
    b, u, a, r, err = await removal()
    print("removal:", b, "| unload:", u, "| removed:", a, "| restart:", r, "| async_remove_entry:", err)
    print(f"RESULT notices_raised={len(b)} count\nRESULT after_unload={len(u)} count\nRESULT after_removal={len(a)} count\nRESULT after_removal_and_restart={len(r)} count")
    print(f"RESULT after_removal_and_restart_perturbed={len((await removal(True))[3])} count")
    print("two entries:", t := await two_entries())
    print("ignore survives:", g := await ignore())
    print(f"RESULT two_entry_rows={t['rows_for_two']} count\nRESULT ignores_lost_on_reload={sum(not v for k,v in g.items() if k.endswith('reload'))} count\nRESULT ignores_lost_on_restart={sum(not v for k,v in g.items() if k.endswith('restart'))} count")
    print(f"RESULT thread_factor={(time.process_time()-P0)/(time.thread_time()-T0):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
asyncio.run(main()); sys.stdout.flush(); os._exit(0)
