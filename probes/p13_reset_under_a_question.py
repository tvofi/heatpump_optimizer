"""P13: the learned COP scale is set aside while the experiment runs: (A) the nominal COP is corrected in the options, (B) the weekly
snapshot is put back, (C) a snapshot is taken in the middle of a pair. Who wins, the reset or the question's own base?
Real coordinator, real store document (payload -> async_load, restore), real _learn_cop. Heating alone, the pump delivers the heat asked."""
import asyncio
from datetime import datetime, timedelta, timezone
import numpy as np
import homeassistant.util.dt as dt
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import const, draw_range as dr, thermal_model as tm
import heatpump_optimizer as pkg

real, T0 = dt.now, datetime(2027, 1, 5, tzinfo=timezone.utc)
name = pkg.__file__.split("/")[-4]
REAL_COP = 3.9


class Loop:
    def __init__(self, nominal, seed=1):
        self.c = _t2_coord(dhw_enabled=False, heat_pump_power_entity="sensor.kw", **{const.CONF_HEAT_PUMP_COP_NOMINAL: nominal})
        self.L, self.rng, self.i, self.nominal = learners_of(self.c), np.random.default_rng(seed), 0, nominal

    def cycle(self):
        c, L = self.c, self.L
        ask = float(self.rng.uniform(3.0, 7.0) / c._thermal_model.compute_cop(-8.0))
        draw = ask * L.cop_scale * self.nominal / REAL_COP * (1 + 0.02 * self.rng.standard_normal())
        c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-8.0)
        c._current_action, c._measured_power = {"power": ask, "dhw_power": 0.0}, draw
        now = T0 + timedelta(days=self.i // 30, minutes=30 * (self.i % 30))
        dt.now = lambda: now
        dr.fold(c._accuracy.draw, draw, (ask, 0.0), c._thermal_params, frozen=False, distorted=False, defrost=False)
        L._learn_cop(c._accuracy.draw)
        dt.now = real
        self.i += 1

    def question(self):
        asks = getattr(self.L.measured_cop, "asks", None)
        probe = asks.space if asks is not None else self.L.measured_cop.probe
        return probe

    def until_running(self, least, most=1500):
        """Run until a question is open and the scale is learned (``least`` cycles), or ``most`` cycles."""
        while self.i < most:
            self.cycle()
            p = self.question()
            if self.i >= least and p.base is not None and p.parked_at is None and len(p.dither.contrasts) >= 2:
                return True
        return False


a = Loop(3.0)
opened = a.until_running(300)
doc = a.L.payload()
print(name, f"(A) nominal 3.0, the pump's own is {REAL_COP}: after {a.i} intervals scale {a.L.cop_scale:.3f}, a question open: {opened}, stored scale {doc['cop_scale']:.3f}, stored base {doc['measured_cop'].get('scale_base')}")
b = Loop(REAL_COP, seed=2)


async def loaded():
    return doc

b.L.store.async_load = loaded
asyncio.run(b.L.async_load())
b.c._accuracy.draw = a.c._accuracy.draw
path = [round(b.L.cop_scale, 3)]
for k in range(600):
    b.cycle()
    if k in (0, 1, 29, 59, 149, 299, 599):
        path.append(round(b.L.cop_scale, 3))
print(name, f"    the nominal corrected to {REAL_COP}, entry reloaded: scale at the load, after 1, 2, 30, 60, 150, 300, 600 intervals {path}; 1.000 is right")

d = Loop(3.0, seed=3)
opened = d.until_running(300)
before = d.L.cop_scale
d.L.restore({**d.L.payload(), "cop_scale": 1.0, "cop_samples": 500})
path = [round(d.L.cop_scale, 3)]
for k in range(60):
    d.cycle()
    if k in (0, 1, 29, 59):
        path.append(round(d.L.cop_scale, 3))
print(name, f"(B) scale {before:.3f}, a question open: {opened}; a snapshot with the scale 1.000 put back: scale at the restore, after 1, 2, 30, 60 intervals {path}")

e = Loop(3.0, seed=4)
opened = e.until_running(300)
got = []
for _ in range(16):
    e.cycle()
    got.append(round(e.L.payload()["cop_scale"], 3))
print(name, f"(C) the scale a snapshot taken in each of 16 intervals would hold, a question open: {opened}: {got}; the learned one is {REAL_COP / 3.0:.3f}")
