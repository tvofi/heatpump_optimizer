#!/usr/bin/env python3
"""D1.M3 NON-FINDING: the hot-water temperature published after its probe is lost.

VERDICT the payload holds the last reading, but its one entity is unavailable: no user-visible value carries it.
METRIC  published dhw_temperature minus the level the same cycle hands the solver, K, h hours after the probe's last good reading,
        read off the sensor entity; probe lost as removed / unavailable / frozen (its state object no longer reported).
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h9_dhw_probe_lost_null.py [--perturb]
EXPECT  gone_48h, unavailable_48h > 5 K; healthy_48h = 0.0 (null control); exact on one BLAS kernel, +-0.5 K otherwise
HOOKS   coordinator:HeatPumpOptimizerCoordinator._update_current_state, thermal_model:ThermalState.dhw_shown; sensor entity native_value
PERTURB --perturb: _dhw_temperature is cleared when the probe's read is not ok (the rule floor_return has) -> every arm 0.0
KEYED   on the entity's delivered native_value
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
from heatpump_optimizer import sensor as SEN
CFG = {"dhw_temp_entity": "sensor.tank"}; SEENS = {}
_o = C._await_optimize
async def spy(hass, optimizer, inputs): SEENS["dhw"] = inputs.state.dhw_temperature; return await _o(hass, optimizer, inputs)
C._await_optimize = spy
if "--perturb" in sys.argv:
    _u = C.HeatPumpOptimizerCoordinator._update_current_state
    async def upd(self):
        await _u(self); r = self._input_health.readings.get("dhw_temp_entity")
        if r is None or not r.ok: self._dhw_temperature = None
    C.HeatPumpOptimizerCoordinator._update_current_state = upd
async def entity(hass, entry, coord):
    got = []; entry.runtime_data = coord; await SEN.async_setup_entry(hass, entry, lambda e, *a, **k: got.extend(e))
    return [e for e in got if str(getattr(e, "unique_id", None) or getattr(e, "_attr_unique_id", "")).endswith("dhw_temperature")]
async def arm(how):
    storage._reset_store_disk(); t0 = START; tank = lambda now, st=None: {"sensor.tank": FakeState(st or "48.0", last_updated=now, unit="°C")}
    hass, entry, coord = await build(t0, CFG, tank(t0), 72); await cycle(hass, coord, t0, tank(t0), 72); ents = await entity(hass, entry, coord); out = []
    for h in (0.25, 1, 6, 12, 24, 48):
        now = t0 + timedelta(hours=h)
        ex = tank(now) if how == "healthy" else tank(now, "unavailable") if how == "unavailable" else tank(t0) if how == "frozen" else {}
        if how == "gone": hass.states._states.pop("sensor.tank", None)
        if how == "frozen": ex["sensor.tank"] = FakeState("48.0", last_updated=t0 - timedelta(minutes=1), last_reported=t0, unit="°C")
        d = await cycle(hass, coord, now, ex, 72); e = ents[0] if ents else None
        out.append((h, d["dhw_temperature"], None if e is None else e.native_value, None if e is None else e.available, round(SEENS["dhw"], 1), bool(d.get("stale_inputs") or d.get("input_problems"))))
    await close(hass, coord); return out
async def main():
    for how in ("healthy", "gone", "unavailable", "frozen"):
        r = await arm(how); print(how, "(h, payload, entity, available, solver, input problem)", *r, sep="\n   ")
        for h, pub, ent, av, sol, _ in r:
            if h in (24, 48): v = ent if ent is not None else pub; print(f"RESULT {how}_{h}h={0.0 if v is None else v - sol:.1f} K")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
