import json
import pathlib
import sys
import types

sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import plant_cells as _pv_pc
from heatpump_optimizer import (
    const as _pv_c,
    process_plant as _pv_plant,
    room_source as _pv_room_source,
    topology as _pv_topo,
)

src = pathlib.Path("tests/features_surface.py").read_text()
start = src.index("# Census preconditions:")
end = src.index("_pv_rooms = {")
block = src[start:end]


class _CachedThermal:
    def __init__(self, real, tp_cache):
        self._real = real
        self._tp_cache = tp_cache
        class _TP:
            @staticmethod
            def from_config(cfg):
                k = json.dumps(cfg, sort_keys=True)
                if k not in tp_cache:
                    tp_cache[k] = real.ThermalParameters.from_config(cfg)
                return tp_cache[k]
        self.ThermalParameters = _TP
    def __getattr__(self, name):
        return getattr(self._real, name)


class _CachedTopo:
    def __init__(self, real):
        self._real = real
        self._desc = {}
        tp_cache = {}
        self._tp_cache = tp_cache
        class _TP:
            @staticmethod
            def from_config(cfg):
                k = json.dumps(cfg, sort_keys=True)
                if k not in tp_cache:
                    tp_cache[k] = real.ThermalParameters.from_config(cfg)
                return tp_cache[k]
        self.ThermalParameters = _TP
    def describe_setup(self, cfg, *a, **kw):
        k = json.dumps(cfg, sort_keys=True)
        if k not in self._desc:
            self._desc[k] = self._real.describe_setup(cfg, *a, **kw)
        return self._desc[k]
    def __getattr__(self, name):
        return getattr(self._real, name)


_cached_topo = _CachedTopo(_pv_topo)
_cached_thermal = _CachedThermal(_pv_pc.thermal_model, _cached_topo._tp_cache)
base_installs = _pv_pc.installs()


def run_block(mod_plant_cells):
    results = []
    class _R:
        def check(self, name, ok, detail=""):
            results.append((name, bool(ok), detail))
    ns = {
        "R": _R(),
        "_pv_cells": mod_plant_cells.cells,
        "_pv_topo": _cached_topo,
        "_pv_c": _pv_c,
        "_pv_plant": _pv_plant,
        "_pv_room_source": _pv_room_source,
    }
    sys.modules["plant_cells"] = mod_plant_cells
    exec(compile(block, "features_surface_slice", "exec"), ns)
    return results


pc_src = pathlib.Path("tests/plant_cells.py").read_text()


def load_mut(name, old, new):
    assert old in pc_src, f"{name}: pattern not found"
    mut_src = pc_src.replace(old, new, 1)
    assert mut_src != pc_src, f"{name}: no-op"
    mod = types.ModuleType("plant_cells")
    mod.__file__ = str(pathlib.Path("tests/plant_cells.py").resolve())
    exec(compile(mut_src, f"mut_{name}", "exec"), mod.__dict__)
    mod.installs = lambda: base_installs
    mod.topology = _cached_topo
    mod.thermal_model = _cached_thermal
    return mod


extra_mutants = [
    (
        "M33_empty_layout_is_not_none",
        "stored_key = str(stored_layout) if stored_layout else None",
        "stored_key = str(stored_layout) if stored_layout is not None else None",
    ),
    (
        "M34_rooms_raw_cfg",
        'if st["plant"]["rooms"]:',
        'if cfg.get(c.CONF_ROOM_TEMPERATURE_ENTITIES):',
    ),
    (
        "M35_drop_inlet_joining_pipe",
        'tags.add("inlet_joining_pipe")',
        "pass",
    ),
    (
        "M36_drop_combi_requested",
        'tags.add("combi_requested")',
        "pass",
    ),
    (
        "M37_drop_dhw_wood_coil_requested",
        'tags.add("dhw_wood_coil_requested")',
        "pass",
    ),
    (
        "M38_drop_hybrid_source",
        'tags.add("hybrid_source")',
        "pass",
    ),
    (
        "M39_unknown_layout_defaults_true",
        "layout_valid = True if stored_key is None else catalog_valid.get(stored_key, False)",
        "layout_valid = True if stored_key is None else catalog_valid.get(stored_key, True)",
    ),
    (
        "M40_room_refusals_reverse",
        "*sorted(room_refusals.values()),",
        "*sorted(room_refusals.values(), reverse=True),",
    ),
    (
        "M41_room_refusals_first_only",
        "*sorted(room_refusals.values()),",
        "*sorted(room_refusals.values())[:1],",
    ),
    (
        "M42_dhw_jacket_ignore_combi",
        'if cfg.get(process_plant.CONF_DHW_EXCHANGER) == "jacket" and not p.combi_tank_active:',
        'if cfg.get(process_plant.CONF_DHW_EXCHANGER) == "jacket":',
    ),
    (
        "M43_cooling_ignore_no_cooling_circuit",
        "if cfg.get(c.CONF_HEAT_PUMP_MODE_ENTITY) and not cfg.get(c.CONF_NO_COOLING_CIRCUIT):",
        "if cfg.get(c.CONF_HEAT_PUMP_MODE_ENTITY):",
    ),
    (
        "M44_main_classification_empty",
        '"classification": classify_cell(config, setup=setup),',
        '"classification": {},',
    ),
    (
        "M45_combi_requested_only_if_dhw",
        "combi_requested = bool(cfg.get(c.CONF_DHW_COMBI_TANK_ENABLED))",
        "combi_requested = bool(cfg.get(c.CONF_DHW_COMBI_TANK_ENABLED)) and p.dhw_enabled",
    ),
    (
        "M46_hybrid_refusal_drop_field",
        '"hybrid_refusal": hybrid_refusal,',
        '"hybrid_refusal": None,',
    ),
    (
        "M47_options_valid_equals_valid",
        '"options_valid": not options_reasons,',
        '"options_valid": not invalid_reasons,',
    ),
    (
        "M48_room_heat_raw_cfg",
        'if any(part["id"] == "room_heat_source" for part in st["plant"]["parts"]):',
        "if cfg.get(c.CONF_EXTERNAL_HEAT_ENABLED):",
    ),
    (
        "M49_dhw_wood_coil_requested_uses_active",
        "if p.dhw_wood_coil_enabled:",
        "if p.dhw_coil_active:",
    ),
    (
        "M50_tanks_joined_drop_two_tank_guard",
        """    if p.two_tank_modelled:
        tags.add("two_tank_modelled")
        if p.tank_coupling == c.TANK_COUPLING_JOINED:
            tags.add("tanks_joined")
        if p.pump_inlet == c.PUMP_INLET_JOINING_PIPE:
            tags.add("inlet_joining_pipe")""",
        """    if p.two_tank_modelled:
        tags.add("two_tank_modelled")
    if p.tank_coupling == c.TANK_COUPLING_JOINED:
        tags.add("tanks_joined")
    if p.pump_inlet == c.PUMP_INLET_JOINING_PIPE:
        tags.add("inlet_joining_pipe")""",
    ),
    (
        "M51_whitespace_layout_is_none",
        "stored_key = str(stored_layout) if stored_layout else None",
        "stored_key = str(stored_layout) if (stored_layout and str(stored_layout).strip()) else None",
    ),
]

killed = 0
survived = []
for name, old, new in extra_mutants:
    mod = load_mut(name, old, new)
    res = run_block(mod)
    failed = [n for n, ok, _ in res if not ok]
    status = "KILLED" if failed else "SURVIVED"
    if failed:
        killed += 1
    else:
        survived.append(name)
    print(f"  {name}: {status} ({len(failed)} failed)", flush=True)
print(f"EXTRA SUMMARY: {killed}/{len(extra_mutants)} killed, {len(survived)} survived: {survived}", flush=True)
