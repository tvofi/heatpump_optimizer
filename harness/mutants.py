"""Reviewer's mutants of the two repairs. python3 mutants.py <tree> <name>: rewrites coordinator.py in that throw-away tree."""
import sys
W = "covering_forecast_row(self._weather_forecast, next(iter(step_starts), midnight)) is None,"
A = "        was, self._mode = self._mode, mode  # before the await: a choice made while Off restores is the newer one (#4751)\n"
B = "        await off_restore.async_mode_change(self.hass, self.entry, _ctx_of(self)._config, was, mode)\n"
Z = "                [0.0] * n_steps,\n                [0.0] * n_steps,\n                solar_steps,"
M = {"w1-old-condition": (W, "not self._weather_forecast,"),
     "w2-judged-at-midnight": (W, "covering_forecast_row(self._weather_forecast, midnight) is None,"),
     "w3-judged-at-the-last-step": (W, "covering_forecast_row(self._weather_forecast, (step_starts or [midnight])[-1]) is None,"),
     "w4-outdoor-default-not-the-measured": ("                [getattr(self, \"_ctx\", self)._current_state.outdoor_temperature] * n_steps,", "                [5.0] * n_steps,"),
     "w5-storm-instead-of-calm": (Z, Z.replace("[0.0]", "[25.0]", 1)),
     "m1-old-order": (A + B, B.replace("was", "self._mode") + "        self._mode = mode\n"),
     "m2-restore-told-the-new-mode": (B, B.replace("was", "self._mode")),
     "m3-set-again-after-the-wait": (B, B + "        self._mode = mode\n"),
     "m4-off-saved-late-from-the-argument": (B, B + "        self._mode = mode if mode == MODE_OFF else self._mode\n")}
p = sys.argv[1] + "/custom_components/heatpump_optimizer/coordinator.py"; s = open(p).read(); a, b = M[sys.argv[2]]
assert s.count(a) == 1, (sys.argv[2], s.count(a)); open(p, "w").write(s.replace(a, b))
