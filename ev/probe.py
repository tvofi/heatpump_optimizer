import json
import pathlib
import sys
import types

sc = json.load(open("tools/ci/selftest_closures.json"))
for k, v in sc.items():
    if isinstance(v, dict):
        for sk, sv in v.items():
            if isinstance(sv, list) and "tests/plant_cells.py" in sv:
                missing = [
                    m
                    for m in (
                        "custom_components/heatpump_optimizer/hybrid_source.py",
                        "custom_components/heatpump_optimizer/room_source.py",
                        "custom_components/heatpump_optimizer/wood_fuel.py",
                    )
                    if m not in sv
                ]
                print("SELFTEST_CLOSURE:", k, sk, "missing=", missing)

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


base_installs = _pv_pc.installs()
base_res = run_block(_pv_pc)
print("BASELINE:")
for n, ok, d in base_res:
    print(" ", "PASS" if ok else "FAIL", n, "" if ok else d)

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


mutants = [
    (
        "M1_layout_valid_always_true",
        "layout_valid = True if stored_key is None else catalog_valid.get(stored_key, False)",
        "layout_valid = True",
    ),
    (
        "M2_combi_invalid_false",
        "combi_invalid = combi_requested and not p.combi_tank_active",
        "combi_invalid = False",
    ),
    (
        "M3_drop_hybrid_refusal",
        "*([hybrid_refusal] if hybrid_refusal is not None else []),",
        "",
    ),
    (
        "M4_drop_room_refusals",
        "*sorted(room_refusals.values()),",
        "",
    ),
    (
        "M5_regime_prefers_stored",
        '"regime": p.topology_layout,',
        '"regime": stored_key or p.topology_layout,',
    ),
    (
        "M6_swap_zone_tag",
        '"two_zone" if p.two_zone_enabled else "single_zone",',
        '"single_zone" if p.two_zone_enabled else "two_zone",',
    ),
    (
        "M7_drop_stale_tag",
        'tags.add("stale_stored_layout")',
        "pass",
    ),
    (
        "M8_drop_room_heat_tag",
        'tags.add("room_heat")',
        "pass",
    ),
    (
        "M9_drop_throttling_tag",
        'tags.add("throttling_valve")',
        "pass",
    ),
    (
        "M10_drop_dhw_jacket_tag",
        'tags.add("dhw_jacket")',
        "pass",
    ),
    (
        "M11_drop_vvc_tag",
        'tags.add("vvc_pump")',
        "pass",
    ),
    (
        "M12_drop_cooling_tag",
        'tags.add("cooling")',
        "pass",
    ),
    (
        "M13_drop_pv_tag",
        'tags.add("pv")',
        "pass",
    ),
    (
        "M14_drop_dhw_wood_coil_tag",
        'tags.add("dhw_wood_coil")',
        "pass",
    ),
    (
        "M15_drop_tanks_joined_tag",
        'tags.add("tanks_joined")',
        "pass",
    ),
    (
        "M16_drop_emitter_tags",
        'tags.add(f"{place}_{emitter}")',
        "pass",
    ),
    (
        "M17_add_wrong_buffer_tag",
        'f"buffer_{process_plant.buffer_presence(cfg, p)}",',
        'f"buffer_{process_plant.buffer_presence(cfg, p)}", "buffer_absent",',
    ),
    (
        "M18_drop_single_zone_tag",
        '"two_zone" if p.two_zone_enabled else "single_zone",',
        '"two_zone" if p.two_zone_enabled else "buffer_absent",',
    ),
    (
        "M19_remove_wood_false_in_room_heat",
        "c.CONF_WOOD_FURNACE_ENABLED: False},",
        "},",
    ),
    (
        "M20_strip_layout_in_two_tank_rh",
        'yield f"{base_label} + {toggle}", {**base, **keys}',
        'yield f"{base_label} + {toggle}", ({k: v for k, v in {**base, **keys}.items() if k != c.CONF_TOPOLOGY_LAYOUT} if base_label == "two tank" and toggle == "room heat" else {**base, **keys})',
    ),
    (
        "M21_drop_room_source_refused_tag",
        'tags.add("room_source_refused")',
        "pass",
    ),
    (
        "M22_drop_dhw_tag",
        'tags.add("dhw")',
        "pass",
    ),
    (
        "M23_drop_rooms_tag",
        'tags.add("rooms")',
        "pass",
    ),
    (
        "M24_drop_meter_sees_dhw_tag",
        'tags.add("meter_sees_dhw")',
        "pass",
    ),
    (
        "M25_drop_cop_sensor_tag",
        'tags.add("cop_sensor")',
        "pass",
    ),
    (
        "M26_drop_pump_max_outlet_tag",
        'tags.add("pump_max_outlet")',
        "pass",
    ),
    (
        "M27_drop_valve_tag",
        'f"valve_{p.mixing_valve_mode}",',
        '"valve_none",',
    ),
    (
        "M28_drop_wood_furnace_tag",
        'tags.add("wood_furnace")',
        "pass",
    ),
    (
        "M29_drop_wood_probe_tag",
        'tags.add("wood_probe")',
        "pass",
    ),
    (
        "M30_drop_two_tank_modelled_tag",
        'tags.add("two_tank_modelled")',
        "pass",
    ),
    (
        "M31_drop_combi_active_tag",
        'tags.add("combi_active")',
        "pass",
    ),
    (
        "M32_drop_hybrid_refused_tag",
        'tags.add("hybrid_refused")',
        "pass",
    ),
]
print("MUTANTS:")
killed = 0
survived = []
for name, old, new in mutants:
    mod = load_mut(name, old, new)
    res = run_block(mod)
    failed = [n for n, ok, _ in res if not ok]
    status = "KILLED" if failed else "SURVIVED"
    if failed:
        killed += 1
    else:
        survived.append(name)
    print(f"  {name}: {status} ({len(failed)} failed)", flush=True)
print(f"SUMMARY: {killed}/{len(mutants)} killed, {len(survived)} survived: {survived}", flush=True)
