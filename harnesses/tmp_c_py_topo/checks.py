"""c_py_topo claim checks. Run from the tree root: PYTHONPATH=tests/hastub python3 <this> [CLAIM]
Prints one line per claim: CLAIM=<id> <true|false> <evidence>. Drives production topology / thermal_model."""
import sys, os
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import topology as T, const as C, mixing_valve as MV, hybrid_source as HS
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState

BASE = {C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", C.CONF_INDOOR_TEMP_ENTITY: "sensor.in"}
def cfg(**kw):
    d = dict(BASE); d.update(kw); return d
VALVE = {C.CONF_MIXING_VALVE_MODE: MV.MODE_SMART_READ}
TWO = {C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_ON}
WOOD = {C.CONF_WOOD_FURNACE_ENABLED: True}
out = {}
def rec(cid, ok, ev): out[cid] = (ok, ev)

def summ(c): return T.render_text_summary(T.describe_setup(c))
def cat(c, key): return next(x for x in T.describe_setup(c)["catalog"] if x["key"] == key)

# unknown layout
try: T.layout_edges("bogus", two_zone=False, wood=False); rec("UNKNOWN", False, "no raise")
except KeyError as e: rec("UNKNOWN", True, f"KeyError {e}")

# not configured: empty slot renders text, configured slot renders entity
s = summ(cfg(**{C.CONF_POWER_ENTITY: "sensor.p"}))
rec("NOTCONF", ("sensor.p" in s) and ("not configured" in s) and not any("Power meter: not configured" in l for l in s.splitlines()),
    "configured slot shows entity; empty shows 'not configured'")

# zones
s1, s2 = summ(cfg()), summ(cfg(**TWO))
p1, p2 = ThermalParameters.from_config(cfg()), ThermalParameters.from_config(cfg(**TWO))
rec("ZONES", ("House: one zone" in s1) == (not p1.two_zone_enabled) and ("House: two zones" in s2) == p2.two_zone_enabled,
    f"one-zone p.two_zone={p1.two_zone_enabled}, two-zone p.two_zone={p2.two_zone_enabled}")

# store up to X: shown iff is_store; X = buffer_max_temp; model clamps charging there
c = cfg(**VALVE, **{C.CONF_BUFFER_TANK_VOLUME: 300, C.CONF_BUFFER_MAX_TEMP: 62})
p = ThermalParameters.from_config(c); s = summ(c)
m = ThermalModel(p); st = ThermalState(); st.buffer_tank_temperature = 61.9
for _ in range(8): st = m.simulate_step(st, 6.0, 5.0, valve_target=20.0)
rec("STORE", p.buffer_is_store and f"used as a store up to {p.buffer_max_temp:.0f} °C" in s and st.buffer_tank_temperature <= 62.0 + 1e-6,
    f"is_store={p.buffer_is_store} max={p.buffer_max_temp} buf_after={st.buffer_tank_temperature:.2f}")
# too small: valve, small volume -> not store, caption; big volume -> no caption
cs = cfg(**VALVE, **{C.CONF_BUFFER_TANK_VOLUME: 35}); ps = ThermalParameters.from_config(cs)
rec("SMALL", (not ps.buffer_is_store) and "too small to store" in summ(cs) and "too small" not in summ(c)
    and ThermalParameters.from_config(cfg(**VALVE, **{C.CONF_BUFFER_TANK_VOLUME: C.BUFFER_STORE_MIN_VOLUME})).buffer_is_store,
    f"35L is_store={ps.buffer_is_store}, min_store_volume={C.BUFFER_STORE_MIN_VOLUME}")
# none (delivery is not throttled)
cn = cfg(); pn = ThermalParameters.from_config(cn)
rec("NOVALVE", (not MV.is_throttling(pn.mixing_valve_mode)) and "none (delivery is not throttled)" in summ(cn) and "none (delivery" not in summ(c),
    f"mode={pn.mixing_valve_mode} throttling={MV.is_throttling(pn.mixing_valve_mode)}")
# coil caption iff dhw_coil_active
coil = cfg(**VALVE, **TWO, **WOOD, **{C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt", C.CONF_DHW_ENABLED: True,
        C.CONF_DHW_TEMP_ENTITY: "sensor.dhw", C.CONF_DHW_WOOD_COIL_ENABLED: True})
nocoil = cfg(**VALVE, **WOOD, **{C.CONF_DHW_ENABLED: True, C.CONF_DHW_TEMP_ENTITY: "sensor.dhw", C.CONF_DHW_WOOD_COIL_ENABLED: True})
pc, pnc = ThermalParameters.from_config(coil), ThermalParameters.from_config(nocoil)
rec("COIL", pc.dhw_coil_active and "coil in the wood tank" in summ(coil) and not pnc.dhw_coil_active and "coil in the wood tank" not in summ(nocoil),
    f"active={pc.dhw_coil_active}/{pnc.dhw_coil_active}")
# own store iff two_tank_modelled
rec("OWNSTORE", pc.two_tank_modelled and "modelled as its own store" in summ(coil) and "own store" not in summ(nocoil),
    f"two_tank={pc.two_tank_modelled}")

# fold caption: shown when wood present & not two-tank; does the model put external heat into the HP tank?
def ext_into_tank(c):
    p = ThermalParameters.from_config(c); m = ThermalModel(p)
    def run(ext):
        st = ThermalState(); st.buffer_tank_temperature = 40.0
        return m.simulate_step(st, 0.0, 5.0, external_heat_kw=ext, valve_target=20.0).buffer_tank_temperature
    return run(5.0) - run(0.0)
fold_cases = {
    "no_valve_1zone": cfg(**WOOD), "no_valve_2zone": cfg(**WOOD, **TWO),
    "single_tank_valve_1zone": cfg(**WOOD, **VALVE, **{C.CONF_BUFFER_TANK_VOLUME: 300}),
    "single_tank_valve_2zone": cfg(**WOOD, **VALVE, **TWO, **{C.CONF_BUFFER_TANK_VOLUME: 300}),
}
bad = []; ev = []
for name, c_ in fold_cases.items():
    shown = "(modelled as heat into the heat-pump tank)" in summ(c_)
    d = ext_into_tank(c_)
    ev.append(f"{name}:shown={shown},dTbuf={d:.3f}")
    if shown and d <= 1e-9: bad.append(name)
rec("FOLD", not bad, f"false_cases={len(bad)} {';'.join(ev)}")

# description no_valve: pump output reaches emitters, tank pass-through with standing loss
def novalve_desc(c):
    p = ThermalParameters.from_config(c); m = ThermalModel(p)
    st = ThermalState(); st.buffer_tank_temperature = 45.0
    a = m.simulate_step(st, 0.0, 5.0)
    return a.buffer_tank_temperature - 45.0
d1, d2 = novalve_desc(cfg()), novalve_desc(cfg(**TWO))
rec("D_NOVALVE", d1 < 0 and d2 < 0, f"tank dT with no input (standing loss): 1zone={d1:.4f} 2zone={d2:.4f}")

# single tank valve: one shared flow; wood folded into HP tank (valved)
d_s1 = ext_into_tank(fold_cases["single_tank_valve_1zone"]); d_s2 = ext_into_tank(fold_cases["single_tank_valve_2zone"])
rec("D_SINGLE", d_s1 > 0 and d_s2 > 0, f"ext heat raises HP tank: 1zone dT={d_s1:.3f} 2zone dT={d_s2:.3f}")

# two tank: wood-first while usable (wood_share=1 when wood>=curve even if HP hotter); both floors fed
from custom_components.heatpump_optimizer.thermal_model import wood_share
w = wood_share(60.0, 65.0, 40.0, 20.0)
rec("D_TWO", w == 1.0 and ("mixing_valve", "upper_zone") in T.layout_edges(C.TOPOLOGY_TWO_TANK_4WAY, two_zone=True, wood=True)
    and ("mixing_valve", "lower_zone") in T.layout_edges(C.TOPOLOGY_TWO_TANK_4WAY, two_zone=True, wood=True),
    f"wood_share(wood 60, hp 65, curve 40)={w}")

# direct slab: radiator (upper) behind valve, slab gets raw tank water
cd = cfg(**VALVE, **TWO, **{C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, C.CONF_BUFFER_TANK_VOLUME: 300})
pd = ThermalParameters.from_config(cd)
rec("D_DIRECT", pd.slab_fed_direct and ("buffer_tank", "lower_zone") in T.layout_edges(C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, two_zone=True, wood=False),
    f"slab_fed_direct={pd.slab_fed_direct}")

# shunt: never selectable/valid
rec("D_SHUNT", (not T.LAYOUTS[C.TOPOLOGY_SLAB_SHUNT].selectable) and not any(
    C.topology_layout_valid(C.TOPOLOGY_SLAB_SHUNT, two_zone=a, throttling=b, wood_probe=w_) for a in (0,1) for b in (0,1) for w_ in (0,1)),
    "selectable=False, valid in 0/8 flag combos")

# requirements against topology_layout_valid
import itertools
def req_ok(key, pred):
    return all(C.topology_layout_valid(key, two_zone=a, throttling=b, wood_probe=w_) == pred(a, b, w_)
               for a, b, w_ in itertools.product((False, True), repeat=3))
rec("R_NOVALVE", req_ok(C.TOPOLOGY_NO_VALVE, lambda a, b, w_: not b), "valid iff not throttling")
rec("R_SINGLE", req_ok(C.TOPOLOGY_SINGLE_TANK_VALVE, lambda a, b, w_: b), "valid iff throttling")
rec("R_DIRECT", req_ok(C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, lambda a, b, w_: b and a and not w_), "valid iff throttling, two-zone, no wood probe")
# two-tank: text says a wood-tank TOP probe; drive the catalog with bottom-only
cb = cfg(**VALVE, **TWO, **WOOD, **{C.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wb"})
vb = cat(cb, C.TOPOLOGY_TWO_TANK_4WAY)["valid"]
pb = ThermalParameters.from_config(cb)
rec("R_TWO", not vb, f"bottom-probe-only install: catalog valid={vb}, model layout={pb.topology_layout}")
# not selectable: no model variant
rec("R_SHUNT", not cat(cfg(**VALVE, **TWO), C.TOPOLOGY_SLAB_SHUNT)["valid"], "slab_shunt valid=False")

# sensor gap heading: only empty slots priced (configured slot ranks 0)
g = T.rank_sensor_gaps(cfg(**{C.CONF_HOUSE_POWER_ENTITY: "sensor.h"}), house_kw=[5]*8, hp_kw=[2]*8)
g2 = T.rank_sensor_gaps(cfg(), house_kw=[5]*8, hp_kw=[2]*8)
hp = lambda rows: next(r for r in rows if r["key"] == C.CONF_HOUSE_POWER_ENTITY)["sek_per_month"]
rec("GAP", hp(g) == 0.0 and hp(g2) > 0, f"house power configured={hp(g)} empty={hp(g2)}")

# hybrid
hy = {C.CONF_HYBRID_SOURCE_ENABLED: True}
def hs(c): return T.describe_setup(c).get("hybrid_source")
c_h = cfg(**VALVE, **{C.CONF_BUFFER_TANK_VOLUME: 300}, **hy)
sh = summ(c_h)
step = HS._available_step(c_h)
rec("HY_CAP", "unlimited" in sh and step.capacity_kw == float("inf"), f"capacity 0 -> step capacity {step.capacity_kw}")
rec("HY_HOLD", "top-up to curve" in sh and step.hold_temp_c is None, f"hold 0 -> hold_temp_c {step.hold_temp_c}")
r = HS.availability_reason(HS._DEFAULT_FLAGS if hasattr(HS, "_DEFAULT_FLAGS") else None, cooling=False, mapped=False, state=None, stale=False) if hasattr(HS, "_DEFAULT_FLAGS") else "n/a"
rec("HY_AVAIL", "always available" in sh, f"no availability entity -> availability_reason(mapped=False)={r!r}")
ref = HS.refusal(c_h); shown = "(configured, not modelled)" in sh
c_ok = None
c_w = dict(c_h); c_w.update(WOOD); ref_w = HS.refusal(c_w); shown_w = "(configured, not modelled)" in summ(c_w)
rec("HY_REFUSE", shown == (ref is not None) and (ref is None) == HS.offered(c_h) and shown_w and ref_w is not None and not HS.offered(c_w),
    f"plain: refusal={ref!r} caption={shown}; wood: refusal={ref_w!r} offered={HS.offered(c_w)} caption={shown_w}")
c_own = dict(c_h); c_own[C.CONF_HYBRID_SOURCE_OWNS_DHW] = True
rec("HY_OWNS", "owns hot water" in summ(c_own) and "owns hot water" not in sh, "caption iff owns_dhw option")

want = sys.argv[1:] or list(out)
for k in want:
    ok, ev = out[k]; print(f"CLAIM={k} {'true' if ok else 'false'} {ev}")
