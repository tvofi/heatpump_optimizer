import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, quiet_windows as Q
from heatpump_optimizer.thermal_model import levels_clamped
import numpy as np
logging.disable(logging.CRITICAL)
PMAX = 3.5
SEEN = {}
_orig = Q.compose_with_silent
def _spy(caps, *a, **k):
    out = _orig(caps, *a, **k); SEEN["caps"] = None if out.caps is None else np.array(out.caps, dtype=float); return out
Q.compose_with_silent = _spy

def run(mod, pmin, src, dhw):
    base = dict(S.GEN_BASE)
    if not dhw:
        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
        base[c.CONF_DHW_ENABLED] = False
    surf = dict(S.METERED_FREQ); states_s = dict(S.METERED_STATES)
    if mod == "auto":
        surf.pop(c.CONF_COMPRESSOR_FREQ_SENSOR); states_s.pop("sensor.hz")
    cfg = {**base, **surf, c.CONF_COMPRESSOR_MODULATION: mod,
           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
    if src == "silent":
        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"; cfg[c.CONF_SILENT_MODE_FRACTION] = 0.6
    elif src == "fuse":
        cfg[c.CONF_FUSE_GUARD_ENABLED] = True; cfg[c.CONF_MAIN_FUSE_A] = 9.13; cfg[c.CONF_MAIN_FUSE_PHASES] = 1
    elif src == "envelope":
        cfg[c.CONF_CAPACITY_CURVE_ENABLED] = True
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in states_s.items()}}
    if not dhw:
        states.pop("sensor.dhw", None)
    hass, coord = S.build(cfg, states, entry_id=f"m_{mod}_{pmin}_{src}_{dhw}")
    if src == "envelope":
        coord._capacity_envelope = {b: [0.1, 10] for b in range(-20, 20)}
    SEEN.clear()
    asyncio.run(coord._async_update_data())
    r = coord._optimization_result
    sp = np.asarray(r.power_schedule, dtype=float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
    tot = sp + dh
    cap = SEEN.get("caps")
    capv = np.full(sp.size, np.inf) if cap is None else np.pad(cap[: sp.size], (0, max(0, sp.size - cap.size)), constant_values=np.inf)
    over = int(np.sum(tot > capv + 1e-3))
    clamped = levels_clamped(cfg)
    sub = int(np.sum((tot > 1e-6) & (tot < pmin - 1e-3))) if clamped else 0
    breach = (r.predictive_info or {}).get("power_cap_breach_c")
    return clamped, None if cap is None else round(float(np.min(cap)), 3), over, sp.size, round(float(tot.max(initial=0.0)), 3), sub, breach

for mod in ("on_off", "modulating", "auto"):
    for pmin in (1.2, 3.0):
        for src in ("silent", "fuse", "envelope"):
            for dhw in (False, True):
                cl, mincap, over, n, mx, sub, br = run(mod, pmin, src, dhw)
                print(f"ROW mod={mod} clamped={cl} p_min={pmin} src={src} dhw={dhw}\tmin_cap={mincap}\tover={over}/{n}\tmax_kw={mx}\tsub_floor={sub}\tbreach_c={br}")
