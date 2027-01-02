"""Second reader: a restart between the first start after the update and its first whole cycle, and a write that ends after the unload."""
import asyncio, os, sys, traceback
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
root = sys.argv[1]
for p in ("tests", "tests/hastub", "custom_components"): sys.path.insert(0, f"{root}/{p}")
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import coordinator, issues
LATCHED = ("cop_degradation", "freq_watchdog", "accuracy_drift")

def home(rows=()):
    hass = FakeHass({}); entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"})
    entry.entry_id, entry.disabled_by = "one", None
    hass.config_entries = NS(async_entries=lambda domain=None: [entry])
    for name in LATCHED if not rows else ():
        ir.async_create_issue(hass, "heatpump_optimizer", name, is_fixable=False, is_persistent=True,
                              severity=ir.IssueSeverity.WARNING, translation_key=name)
    for (domain, name), row in dict(rows).items():  # what the registry brings back of a persistent notice
        ir.async_create_issue(hass, domain, name, is_fixable=False, is_persistent=True,
                              severity=ir.IssueSeverity.WARNING, translation_key=getattr(row, 'translation_key', name))
    return hass, entry

def up(hass): return sorted(i for _, i in ir.async_get(hass).issues)

def cycle(hass, entry):
    """The end of a whole cycle of an entry none of whose latches stands."""
    if hasattr(issues, "settle"):
        issues.settle(hass, entry, {}, lambda: dict.fromkeys(LATCHED, False))
        return
    async def loaded(): return None
    coord = NS(hass=hass, entry=entry, _freq_fallback=False, _learned=NS(async_start=loaded, cop_health_cusum=NS(tripped=False)))
    asyncio.run(coordinator._async_start_learned(coord))
    issues.clear_issue(hass, "accuracy_drift", entry.entry_id)  # _async_load_snapshots, where the ring is not alarmed
    issues.clear_unraised(hass, entry.entry_id)

try:
    hass, entry = home(); issues.adopt(hass); cycle(hass, entry)
    print("no restart before the first whole cycle (null control): left up", up(hass))
    hass, entry = home(); issues.adopt(hass); rows = dict(ir.async_get(hass).issues)
    hass, entry = home(rows); print('  brought over the restart:', up(hass))
    issues.adopt(hass); cycle(hass, entry); cycle(hass, entry)
    print("one restart before the first whole cycle:               left up", up(hass))
except Exception: print("restart ERROR", " | ".join(traceback.format_exc().splitlines()[-4:]))
try:
    for late in (False, True):
        hass, entry = home({("x", "x"): None})
        kw = dict(is_fixable=False, severity=ir.IssueSeverity.WARNING, translation_key="pump_write_ignored")
        issues.create_issue(hass, "heatpump_optimizer", "pump_write_ignored", "one", **kw)
        issues.release(hass, "one")
        if late: issues.create_issue(hass, "heatpump_optimizer", "pump_write_ignored", "one", **kw)
        issues.clear_unraised(hass, "one")
        print("raised again after the unload:" if late else "raised before the unload (null control):", [i for i in up(hass) if i != "x"])
except Exception: print("late ERROR", " | ".join(traceback.format_exc().splitlines()[-4:]))
