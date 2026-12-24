"""Reviewer-built: the finder's own m7lib, plant anchors and controls, driving seams of the issues' stated sets."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L
import m7_hub_event_lambda as EV
import m7_payload_unfollowed_expr as PY
import m7_family_orphan_nonliteral as OV
import m7_unused_boundary_respelled as BD
A = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'
H = "def _m7_bump(cfg):\n    cfg.comfort_weight = 1.0\n"
CF = 'getattr(self, "_ctx", self)._opt_config'
def hub(body, helper=H):
    def ap(root):
        L.edit(root, "coordinator.py", A, A + "".join("        " + x + "\n" for x in body.split("\n")))
        L.append(root, "coordinator.py", helper)
    return ap
def tup(r):
    p = r / L.PKG / "const.py"; t = p.read_text(); a = t.index(OV.HEAD); b = t.index("\n}\n", a)
    p.write_text(t[:a] + "ENTITY_FAMILY_OVERRIDES, _M7 = {\n" + t[a + len(OV.HEAD):b] + "\n}, 1\n" + t[b + 3:])
arms = {
 "hub": ("hub_solve_writes", None, {
  "control_direct": hub(f"_m7_bump({CF})"),
  "nested_def_calls_helper": hub(f"def _i(cfg):\n    _m7_bump(cfg)\n_i({CF})"),
  "list_append": hub(f"hubs = []\nhubs.append({CF})\nfor cfg in hubs:\n    cfg.comfort_weight = 1.0"),
  "dict_store": hub(f"d = {{}}\nd['c'] = {CF}\nd['c'].comfort_weight = 1.0"),
  "dict_items": hub(f"d = {{'c': {CF}}}\nfor _k, cfg in d.items():\n    cfg.comfort_weight = 1.0"),
  "enumerate": hub(f"for _i, cfg in enumerate([{CF}]):\n    cfg.comfort_weight = 1.0"),
 }),
 "event": ("hub_solve_writes", None, {
  "control_by_reference": EV.plant(None),
  "bound_wrapper_object": lambda r: (EV.plant("            self.hass, [entity], _M7Wrap(self._on_defrost_event)\n")(r),
     L.append(r, "coordinator.py", "class _M7Wrap:\n    def __init__(self, cb):\n        self.cb = cb\n\n    def __call__(self, event):\n        self.cb(event)\n")),
 }),
 "payload": ("untyped_payload_keys", None, {
  "control_return_d": PY.plant("d"),
  "for_bound": PY.plant("d", merge="        for extra in (_m7_view(),):\n            data = {**data, **extra}\n"),
  "dict_comprehension": PY.plant("{k: v for k, v in d.items()}"),
 }),
 "override": ("family_orphan_overrides", None, {
  "control_literal_entry": OV.entry('    "prediction_accuracy": "m7",\n'),
  "tuple_target": lambda r: (OV.entry('    "prediction_accuracy": "m7",\n')(r), tup(r)),
  "operator_setitem": lambda r: L.append(r, "const.py", 'import operator\n\noperator.setitem(ENTITY_FAMILY_OVERRIDES, "prediction_accuracy", "m7")\n'),
 }),
 "c7": ("unread_private_globals", None, {
  "control_tuple": lambda r: L.append(r, "diagnostics.py", "_KEEP_ALIVE = (lambda o: o._a2,)\n"),
  "tuple_target": lambda r: L.append(r, "diagnostics.py", "_KEEP_ALIVE, _KEEP_B = (lambda o: o._a2), 1\n"),
  "walrus": lambda r: L.append(r, "diagnostics.py", "(_KEEP_ALIVE := (lambda o: o._a2))\n"),
  "self_rebind": lambda r: L.append(r, "diagnostics.py", "_KEEP_ALIVE = []\n_KEEP_ALIVE = _KEEP_ALIVE + [lambda o: o._a2]\n"),
 }),
 "boundary": ("unused_boundary_imports", "layering", {
  "control_unread_import": BD.plant("import homeassistant\n"),
  "tuple_bound_unread": BD.plant('import importlib\n\n_a, _b = importlib.import_module("homeassistant"), 1\n'),
  "tuple_discarded": BD.plant('import importlib\n\n(importlib.import_module("homeassistant"),)\n'),
 }),
}
g = sys.argv[1]
if __name__ == "__main__":
    m, job, a = arms[g]
    a = {"baseline": None, **{k: v for k, v in a.items() if len(sys.argv) < 3 or k in sys.argv[2:]}}
    res = L.run(m, a, job)
