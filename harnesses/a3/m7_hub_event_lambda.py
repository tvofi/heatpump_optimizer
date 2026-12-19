"""hub_solve_writes hole (C16): an event root is a coordinator method passed BY REFERENCE
(``self._on_x``, or inside ``partial(self._on_x, ..)``) to a call outside the package. The same callback
handed over wrapped in a lambda -- ``lambda event: self._on_x(event)``, the usual way to adapt a
signature -- is no root, so its hub writes read as no site.

Plant: an in-place write ``ctx._current_state.outdoor_temperature = 0.0`` in ``_on_defrost_event``
(today an event root: ``async_track_state_change_event(self.hass, [entity], self._on_defrost_event)``).
Control: the write, subscription unchanged -> +1.
Respelled: the write, subscription ``lambda event: self._on_defrost_event(event)`` -> 0.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

BODY = '        raw = getattr(getattr(event, "data", {}).get("new_state"), "state", None)\n'
WRITE = '        getattr(self, "_ctx", self)._current_state.outdoor_temperature = 0.0\n'
SUB = "            self.hass, [entity], self._on_defrost_event\n"


def plant(sub: str | None):
    def apply(root):
        L.edit(root, "coordinator.py", BODY, WRITE + BODY)
        if sub:
            L.edit(root, "coordinator.py", SUB, sub)
    return apply


arms = {
    "baseline": None,
    "control_by_reference": plant(None),
    "control_partial": plant("            self.hass, [entity], functools.partial(self._on_defrost_event)\n"),
    "wrapped_in_lambda": plant("            self.hass, [entity], lambda event: self._on_defrost_event(event)\n"),
}

if __name__ == "__main__":
    res = L.run("hub_solve_writes", arms)
    L.verdict(res, "control_by_reference", ["wrapped_in_lambda"])
