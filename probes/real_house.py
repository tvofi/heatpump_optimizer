"""A house for learner_loop.py's scenarios and the random search, driven through the real coordinator: draw_range.fold, ThermalLearning._learn_cop,
the two stores' own documents at a restart. Nothing of the learner's order of calls is repeated here."""
import asyncio, json
from datetime import timedelta
import numpy as np
import homeassistant.util.dt as dt
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import const, draw_range as dr, thermal_model as tm
from heatpump_optimizer.accuracy import AccuracyTracker

REAL_NOW = dt.now
EARLIER = ("cop", "curve_dhw", "dhw_temp", "at", "scale_response", "scale_base")  # what v12.0.0 stores of measured_cop


class RealHouse:
    def __init__(self, seed=1, top=3.0, **config):
        self.config = {"dhw_enabled": True, "heat_pump_power_entity": "sensor.kw", "heat_pump_max_power": top, "heat_pump_min_power": 0.2 * top, **config}
        self.rng, self.first, self.n, self.noise, self.why = np.random.default_rng(seed), None, 0, None, {}
        self._build()

    def _build(self, learned=None, tracked=None):
        self.c = _t2_coord(**self.config)
        self.L, self.p = learners_of(self.c), self.c._thermal_params
        if learned is not None:
            async def loaded():
                return learned
            self.L.store.async_load = loaded
            asyncio.run(self.L.async_load())
        if tracked is not None:
            self.c._accuracy = AccuracyTracker.from_dict(tracked)

    def documents(self):
        return json.loads(json.dumps(self.L.payload())), json.loads(json.dumps(self.c._accuracy.as_dict()))

    def restart(self, **config):
        """A restart, or a reload after the options changed (``config``)."""
        docs = self.documents()
        self.config.update(config)
        self._build(*docs)

    def updated(self, scale, samples=500):
        """The first start of this tree on what v12.0.0 left: a scale it had learned, none of what came after it."""
        learned, tracked = self.documents()
        learned.update({"cop_scale": scale, "cop_samples": samples, "measured_cop": {k: v for k, v in learned["measured_cop"].items() if k in EARLIER}})
        self._build(learned, None)

    @property
    def scale(self):
        return self.L.cop_scale

    @property
    def folds(self):
        return self.L.cop_samples

    @property
    def draw(self):
        return self.c._accuracy.draw

    @property
    def cop(self):
        return self.L.measured_cop

    def cycle(self, now, ask, drew, hot=False):
        import m6
        self.n += 1
        drew = min(drew * (1 + (m6.NOISE if self.noise is None else self.noise) * self.rng.standard_normal()), float(self.p.max_electrical_power))
        split = (0.0, ask) if hot else (ask, 0.0)
        self.c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=16.0 if hot else 8.0, dhw_temperature=48.0)
        self.c._current_action, self.c._measured_power = {"power": split[0], "dhw_power": split[1]}, drew
        dt.now = lambda: now
        try:
            dr.fold(self.c._accuracy.draw, drew, split, self.p, frozen=False, distorted=False, defrost=False)
            self.L._learn_cop(self.c._accuracy.draw)
        finally:
            dt.now = REAL_NOW
        why = self.L.measured_cop.refusal
        self.why[why] = self.why.get(why, 0) + 1
        if self.first is None and self.cop.scale_response != "pending":
            self.first = self.n, self.cop.scale_response

    def state(self):
        return f"scale {self.scale:.3f}, verdict {self.cop.scale_response}, window {dr.ask_evidence(self.draw)}, folds {self.folds}, refusals {self.why}"
