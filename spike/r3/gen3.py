"""Round 3 spike: single-matrix whole-house builder with:
- grid_fee_mode removed from base_axes so day owns grid_fee_mode exclusively
  (ordinary-day twin is never confounded by grid_fee_mode);
- SWITCH_COMPANIONS applied after the switch loop (never clobbered to False);
- gate_switches_by_forms called in main() so committed rows3.json has refused=0;
- derived DEFAULT_*_ENABLED switches, combi option ON, physics-based pump sizing.
"""
import asyncio
import itertools
import json
import math
import random
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]

import numpy as np  # noqa: E402
import generality_matrix as M  # noqa: E402
from heatpump_optimizer import const as C, grid_fee, heat_curve, power_guard, wood_fuel  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
from profiles import weather  # noqa: E402

#: Whole-house axes added in generality_matrix (not in enumerate.py).
STORES = {
    "hot_water": ["tank", "none", "combi"],
    "buffer": ["absent", "small", "store"],
}
DAYS = [
    "ordinary",
    "away",
    "quiet_hours",
    "pump_held_off",
    "grid_fee_rules",
    "grid_fee_entity",
    "power_tariff",
    "own_solar",
]

#: Axes from enumerate.py that are owned exclusively by house axes (avoid double-owning / confounding).
BASE_AXES_OWNED_BY_DAY = frozenset({
    "grid_fee_mode",  # day owns grid_fee_mode: grid_fee_rules -> rules, grid_fee_entity -> entity, all others -> none
})

#: Switches already represented directly by STORES / DAYS (avoid double-owning).
OWNED_BY_HOUSE_AXES = {
    "CONF_DHW_COMBI_TANK_ENABLED",  # hot_water == "combi"
    "CONF_AWAY_ENABLED",            # day == "away"
    "CONF_PEAK_TARIFF_ENABLED",     # day == "power_tariff"
    "CONF_PV_ENABLED",              # day == "own_solar"
}

#: Companion settings for switches that need one to pass forms or be meaningful.
#: Applied AFTER the switch loop so a later iteration cannot overwrite a companion back to False.
SWITCH_COMPANIONS = {
    "CONF_MOLD_GUARD_ENABLED": {C.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.matrix_indoor_humidity"},
    "CONF_FUSE_GUARD_ENABLED": {C.CONF_HOUSE_POWER_ENTITY: "sensor.matrix_house_power"},
    "CONF_DHW_QUANTILE_TARGETS_ENABLED": {C.CONF_DHW_TEMP_ENTITY: "sensor.matrix_dhw_temp"},
    "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED": {C.CONF_DHW_LEGIONELLA_ENABLED: True},
    "CONF_DHW_FREE_DISINFECTION_ENABLED": {C.CONF_DHW_LEGIONELLA_ENABLED: True},
    "CONF_IMMERSION_FEEDBACK_ENABLED": {C.CONF_POWER_ENTITY: "sensor.matrix_power"},
    "CONF_FLOW_CURVE_COP_ENABLED": {C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.matrix_heat_pump_supply_temp"},
}

#: Structural axes whose combinations are checked exhaustively by the forms.
STRUCT_NAMES = [
    "layout",
    "mixing_valve_mode",
    "two_zone_mode",
    "valve_write_target",
    "price_source",
    "CONF_PRICE_ENTITY",
    "CONF_WOOD_TANK_TOP_ENTITY",
    "CONF_WOOD_TANK_BOTTOM_ENTITY",
    "hot_water",
    "buffer",
]


def load_house_base_axes():
    """Load enumerate.py axes minus axes owned exclusively by STORES/DAYS."""
    base_axes, tot, spec = M.load_population()
    dropped = sorted(k for k in base_axes if k in BASE_AXES_OWNED_BY_DAY)
    filtered = {k: v for k, v in base_axes.items() if k not in BASE_AXES_OWNED_BY_DAY}
    return filtered, dropped, tot, spec


def discover_switches():
    """Derive all DEFAULT_*_ENABLED booleans directly from const.py."""
    shipped_off = sorted(
        "CONF_" + k[len("DEFAULT_"):]
        for k, v in vars(C).items()
        if k.startswith("DEFAULT_") and k.endswith("_ENABLED") and v is False
        and hasattr(C, "CONF_" + k[len("DEFAULT_"):])
    )
    shipped_on = sorted(
        "CONF_" + k[len("DEFAULT_"):]
        for k, v in vars(C).items()
        if k.startswith("DEFAULT_") and k.endswith("_ENABLED") and v is True
        and hasattr(C, "CONF_" + k[len("DEFAULT_"):])
    )
    axes_sw = {
        sw: ["off", "on"]
        for sw in shipped_off + shipped_on
        if sw not in OWNED_BY_HOUSE_AXES
    }
    return shipped_off, shipped_on, axes_sw


def _ceil_half(x: float) -> float:
    return math.ceil(x * 2.0) / 2.0


def pump_size_for(hl_kw_per_k: float, climate: str, target_c: float = 21.0) -> tuple[float, float]:
    """Physics-based pump sizing: 1.25x design heat loss at the climate's coldest hour.

    Clamped to config_flow's _number(1, 20, 0.5, 'kW') and _number(0, 10, 0.5, 'kW').
    """
    ot = np.asarray(weather(climate, datetime(2026, 1, 15))[0], float)
    min_out = float(ot.min())
    q_design = hl_kw_per_k * max(target_c - min_out, 5.0)
    cop_est = float(np.clip(3.4 + 0.05 * min_out - 0.03 * (35.0 - 40.0), 1.6, 5.5))
    p_max = min(20.0, max(1.0, _ceil_half(1.25 * q_design / cop_est)))
    p_min = 0.5 if p_max <= 6.0 else 1.0
    if p_max <= 1.0:
        p_min = 0.0
    return p_max, p_min


def apply_day(cfg: dict, day: str) -> dict:
    """Apply the house's special day.

    day owns CONF_GRID_FEE_MODE exclusively: grid_fee_rules sets "rules",
    grid_fee_entity sets "entity", and all other days (including ordinary)
    set "none". Therefore ordinary_twin_row differs only in the house's own
    special-day keys and never confounds grid_fee_mode.
    """
    out = dict(cfg)
    out[C.CONF_GRID_FEE_MODE] = grid_fee.MODE_NONE
    out[C.CONF_AWAY_ENABLED] = False
    out[C.CONF_PEAK_TARIFF_ENABLED] = False
    out[C.CONF_PV_ENABLED] = False
    if day == "ordinary":
        pass
    elif day == "away":
        out[C.CONF_AWAY_ENABLED] = True
        out[C.CONF_AWAY_TEMPERATURE] = 17.0
        out[C.CONF_AWAY_PRESENCE_ENTITY] = "person.matrix_away"
    elif day == "quiet_hours":
        # Exercises quiet_windows silent cap (power_caps_extra = fraction * p_max, issue #4942).
        out[C.CONF_QUIET_SILENT_WINDOWS] = "00:00-09:00,22:00-24:00"
        out[C.CONF_SILENT_MODE_FRACTION] = 0.6
        out[C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY] = "switch.matrix_heat_pump_capacity_limited"
    elif day == "pump_held_off":
        out[C.CONF_QUIET_OFF_WINDOWS] = "06:00-09:00"
    elif day == "grid_fee_rules":
        out[C.CONF_GRID_FEE_MODE] = grid_fee.MODE_RULES
        out[C.CONF_GRID_FEE_RULES] = "06:00-10:00 = 1.5, 16:00-20:00 = 1.5"
        out[C.CONF_GRID_FEE_FIXED] = 0.15
    elif day == "grid_fee_entity":
        out[C.CONF_GRID_FEE_MODE] = grid_fee.MODE_ENTITY
        out[C.CONF_GRID_FEE_ENTITY] = "sensor.matrix_grid_fee"
        out[C.CONF_GRID_FEE_FIXED] = 0.15
    elif day == "power_tariff":
        out[C.CONF_PEAK_TARIFF_ENABLED] = True
        out[C.CONF_PEAK_TARIFF_PRICE] = 60.0
    elif day == "own_solar":
        out[C.CONF_PV_ENABLED] = True
        out[C.CONF_PV_PEAK_KW] = 5.0
        out[C.CONF_PV_EXPORT_PRICE] = 0.3
    return out


#: Exact config keys each special day is allowed to change relative to its ordinary twin.
DAY_OWNED_KEYS = {
    "ordinary": frozenset(),
    "away": frozenset({C.CONF_AWAY_ENABLED, C.CONF_AWAY_TEMPERATURE, C.CONF_AWAY_PRESENCE_ENTITY}),
    "quiet_hours": frozenset({
        C.CONF_QUIET_SILENT_WINDOWS,
        C.CONF_SILENT_MODE_FRACTION,
        C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    }),
    "pump_held_off": frozenset({C.CONF_QUIET_OFF_WINDOWS}),
    "grid_fee_rules": frozenset({C.CONF_GRID_FEE_MODE, C.CONF_GRID_FEE_RULES, C.CONF_GRID_FEE_FIXED}),
    "grid_fee_entity": frozenset({C.CONF_GRID_FEE_MODE, C.CONF_GRID_FEE_ENTITY, C.CONF_GRID_FEE_FIXED}),
    "power_tariff": frozenset({C.CONF_PEAK_TARIFF_ENABLED, C.CONF_PEAK_TARIFF_PRICE}),
    "own_solar": frozenset({C.CONF_PV_ENABLED, C.CONF_PV_PEAK_KW, C.CONF_PV_EXPORT_PRICE}),
}


def ordinary_twin_row(row: dict) -> dict:
    """Same house with its special day removed (grid_fee_mode stays 'none' for non-grid-fee days)."""
    return {**row, "day": "ordinary"}


def switch_can_apply(sw: str, cfg: dict) -> bool:
    """Product's own `when=` / plant preconditions from config_flow.py."""
    if sw in ("CONF_DHW_WOOD_COIL_ENABLED", "CONF_EXTERNAL_HEAT_ENABLED"):
        return wood_fuel.wood_furnace_on(cfg)
    if sw == "CONF_CURVE_LEARNING_ENABLED":
        return heat_curve.commanded(cfg)
    if sw == "CONF_PEAK_GUARD_ENABLED":
        return power_guard.has_lever(cfg)
    if sw in (
        "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED",
        "CONF_DHW_FREE_DISINFECTION_ENABLED",
        "CONF_DHW_QUANTILE_TARGETS_ENABLED",
        "CONF_DHW_LEGIONELLA_ENABLED",
        "CONF_DHW_SCHEDULE_ENABLED",
    ):
        return bool(cfg.get(C.CONF_DHW_ENABLED, False))
    return True


def config(
    row: dict,
    spec: dict,
    *,
    apply_sizing: bool = True,
    use_day: bool = True,
    colder: bool = False,
) -> dict:
    c = M.row_to_config(row, spec)
    hw, buf = row.get("hot_water", "tank"), row.get("buffer", "absent")
    c[C.CONF_BUFFER_TANK_VOLUME] = {"absent": 35.0, "small": 60.0, "store": 500.0}[buf]
    c[C.CONF_DHW_ENABLED] = hw != "none"
    if hw == "combi":
        c[C.CONF_DHW_COMBI_TANK_ENABLED] = True
    else:
        c.pop(C.CONF_DHW_COMBI_TANK_ENABLED, None)

    # Apply derived feature switches only where product preconditions hold.
    # Collect companion defaults and apply them AFTER the switch loop so a later
    # switch iteration (e.g. CONF_DHW_LEGIONELLA_ENABLED="off") cannot clobber them.
    companions_needed: dict[str, object] = {}
    for k, v in row.items():
        if k.startswith("CONF_") and k.endswith("_ENABLED"):
            conf_key = getattr(C, k)
            if v == "on" and switch_can_apply(k, c):
                c[conf_key] = True
                for ck, cv in SWITCH_COMPANIONS.get(k, {}).items():
                    companions_needed[ck] = cv
            else:
                c[conf_key] = False
    for ck, cv in companions_needed.items():
        if isinstance(cv, bool) and cv is True:
            c[ck] = True
        else:
            c.setdefault(ck, cv)

    # day owns CONF_GRID_FEE_MODE exclusively (no base_axes override possible).
    if use_day:
        c = apply_day(c, row.get("day", "ordinary"))
    else:
        c = apply_day(c, "ordinary")

    # Apply physics-based pump sizing for the house's heat loss and run climate.
    if apply_sizing:
        ranges = M._flow_range_levels(spec)
        hl = float(ranges["house_size"][row.get("house_size", "default")]["heat_loss_kw_per_c"])
        clim = "winter_cold" if colder else row.get("climate", "winter_cold")
        p_max, p_min = pump_size_for(hl, clim)
        c[C.CONF_HEAT_PUMP_MAX_POWER] = p_max
        c[C.CONF_HEAT_PUMP_MIN_POWER] = p_min
    return c


def gate_switches_by_forms(c: dict) -> tuple[dict, list[str]]:
    """Ask the forms' validators whether each enabled switch fits this house.

    Turns off any switch key the forms refuse (e.g. flow_curve_cop_enabled with
    a mixing valve, or dhw_wood_coil_enabled with a combi tank). No hand-written
    compatibility list is kept.
    """
    dropped: list[str] = []
    out = dict(c)
    for _ in range(4):
        errs = errors(out)
        if not errs:
            break
        sw_errs = [k for k in errs if k.endswith("_enabled") and out.get(k) is True]
        if not sw_errs:
            break
        for k in sw_errs:
            if k == C.CONF_DHW_COMBI_TANK_ENABLED and out.get(C.CONF_DHW_WOOD_COIL_ENABLED):
                # Prefer keeping the structural hot_water=combi axis over the wood-coil switch.
                out[C.CONF_DHW_WOOD_COIL_ENABLED] = False
                dropped.append(C.CONF_DHW_WOOD_COIL_ENABLED)
            else:
                out[k] = False
                dropped.append(k)
    return out, dropped


def errors(c: dict) -> dict[str, str]:
    return asyncio.run(M.run_config_validators(c))


def structure(axes: dict, spec: dict):
    default = {a: v[0] for a, v in axes.items()}
    good = []
    why = {}
    for combo in itertools.product(*(axes[n] for n in STRUCT_NAMES)):
        r = {**default, **dict(zip(STRUCT_NAMES, combo))}
        r["day"] = "ordinary"
        c = config(r, spec, apply_sizing=True, use_day=False)
        e = errors(c)
        if not e:
            good.append(dict(zip(STRUCT_NAMES, combo)))
        else:
            for p in itertools.combinations(zip(STRUCT_NAMES, combo), 2):
                why.setdefault(p, set()).update(e.values())
    return STRUCT_NAMES, good, why


def cover(axes: dict, names: list[str], good: list[dict], seed: int = 0, full: list[dict] | None = None):
    order = sorted((a for a in axes if a not in names), key=lambda a: (-len(axes[a]), a))
    key = lambda a, x, b, y: (a, x, b, y) if a < b else (b, y, a, x)
    ns = set(names)
    possible = {
        tuple(sorted(g.items())[i]) + tuple(sorted(g.items())[j])
        for g in good
        for i in range(len(names))
        for j in range(i + 1, len(names))
    }
    allp = M.all_expected_pairs(axes)
    never = {p for p in allp if p[0] in ns and p[2] in ns and p not in possible}
    open_ = set(allp) - never
    rows = []
    unmet = []
    todo = list(full or [])
    rng = random.Random(seed)
    while open_ or todo:
        best = None
        for _ in range(4):
            if todo:
                g = todo[0]
            else:
                pool = rng.sample(good, min(len(good), 200))
                need = rng.choice(sorted(open_)[:4000]) if len(open_) < 4000 else rng.choice(tuple(itertools.islice(open_, 4000)))
                must = {k: v for k, v in ((need[0], need[1]), (need[2], need[3]))}
                pool = [x for x in good if all(x[k] == v for k, v in must.items() if k in ns)] or pool
                g = max(
                    rng.sample(pool, min(len(pool), 60)),
                    key=lambda x: sum(key(a, x[a], b, x[b]) in open_ for a, b in itertools.combinations(names, 2)),
                )
            r = dict(g)
            rest = order[:]
            if not todo:
                for k, v in must.items():
                    if k not in ns:
                        r[k] = v
                        rest.remove(k)
            head, tail = rest[:12], rest[12:]
            rng.shuffle(tail)
            for a in head + tail:
                r[a] = max(
                    axes[a],
                    key=lambda v: (sum(key(a, v, b, y) in open_ for b, y in r.items()), rng.random()),
                )
            s = sorted(r.items())
            got = {p for i, (a, x) in enumerate(s) for b, y in s[i + 1 :] if (p := (a, x, b, y)) in open_}
            if best is None or len(got) > len(best[1]):
                best = (r, got)
        rows.append(best[0])
        open_ -= best[1]
        if todo:
            todo.pop(0)
        elif not best[1]:
            rows.pop()
            open_.discard(need)
            unmet.append(need)
    return rows, never, unmet


def main():
    out_path = Path(sys.argv[1])
    base_axes, dropped_base, tot, spec = load_house_base_axes()
    shipped_off, shipped_on, sw_axes = discover_switches()
    print(f"base axes (after removing {dropped_base}): {len(base_axes)} levels: {sum(len(v) for v in base_axes.values())}")
    print(f"DEFAULT_*_ENABLED: {len(shipped_off)} False, {len(shipped_on)} True; switch axes added: {len(sw_axes)}")
    print(f"owned by STORES/DAYS: {sorted(OWNED_BY_HOUSE_AXES)}")

    axes = {**base_axes, **STORES, "day": DAYS, **sw_axes}
    t = time.time()
    names, good, why = structure(axes, spec)
    n_tried = len(list(itertools.product(*(axes[n] for n in names))))
    print(f"structures tried {n_tried} accepted {len(good)} s {round(time.time() - t, 1)}")

    first = {a: v[0] for a, v in axes.items()}

    def plant_key(g):
        p = ThermalParameters.from_config(config({**first, **g}, spec, use_day=False))
        return (g["layout"], g["mixing_valve_mode"], p.two_zone_enabled, p.wood_tank_configured, g["hot_water"], g["buffer"])

    uniq = {}
    for g in good:
        uniq.setdefault(plant_key(g), g)
    print(f"accepted unique plants: {len(uniq)}")

    out = {
        "base_axes_count": len(base_axes),
        "dropped_base_axes": dropped_base,
        "switch_axes": sorted(sw_axes),
        "shipped_off": shipped_off,
        "shipped_on": shipped_on,
    }
    for label, full in (("pairs_only", None), ("houses", list(uniq.values()))):
        t = time.time()
        rows, never, unmet = cover(axes, names, good, seed=0, full=full)
        # Apply gate_switches_by_forms so committed rows have refused=0 (same rule generality_matrix.houses() must call).
        bad = []
        dropped_total = Counter()
        dropped_per_row = []
        confounded = []
        for i, r in enumerate(rows):
            raw_cfg = config(r, spec, apply_sizing=True, use_day=True)
            cfg, dropped = gate_switches_by_forms(raw_cfg)
            dropped_per_row.append(dropped)
            for dk in dropped:
                dropped_total[dk] += 1
            e = errors(cfg)
            if e:
                bad.append((i, e))
            # Verify ordinary twin differs ONLY in day-owned keys (never confounded by grid_fee_mode).
            twin_raw = config(ordinary_twin_row(r), spec, apply_sizing=True, use_day=True)
            twin_cfg, _ = gate_switches_by_forms(twin_raw)
            diff_keys = {
                k for k in set(cfg) | set(twin_cfg)
                if repr(cfg.get(k, "<MISSING>")) != repr(twin_cfg.get(k, "<MISSING>"))
            }
            extra_diff = diff_keys - DAY_OWNED_KEYS[r["day"]]
            if extra_diff:
                confounded.append((i, r["day"], sorted(extra_diff)))
        slab = sum("slab_shunt" in p for p in never)
        other = sum("slab_shunt" not in p for p in never)
        print(
            f"{label}: houses={len(rows)} total_pairs={len(M.all_expected_pairs(axes))} "
            f"impossible={len(never)} (slab_shunt={slab}, other={other}) unmet={len(unmet)} "
            f"refused={len(bad)} twin_confounded={len(confounded)} dropped={dict(dropped_total)} s={round(time.time() - t, 1)}"
        )
        if bad:
            print("  sample refused:", bad[:5])
        if confounded:
            print("  sample confounded:", confounded[:5])
        if label == "houses":
            out["houses"] = rows
            out["dropped_switches_per_row"] = dropped_per_row
            out["dropped_switches_total"] = dict(dropped_total)
            out["impossible_total"] = len(never)
            out["impossible_slab_shunt"] = slab
            out["impossible_other"] = other
            out["impossible_other_sample"] = sorted(p for p in never if "slab_shunt" not in p)
            out["unmet"] = unmet
            out["refused"] = bad
            out["twin_confounded"] = confounded

    # Switch ON/OFF counts + companion consistency check after gate_switches_by_forms.
    rows = out["houses"]
    sw_on = Counter()
    sw_off = Counter()
    grid_fee_counts = Counter()
    el_bad = fr_bad = 0
    for r in rows:
        cfg, _ = gate_switches_by_forms(config(r, spec, apply_sizing=True, use_day=True))
        grid_fee_counts[cfg[C.CONF_GRID_FEE_MODE]] += 1
        if cfg.get(C.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED) and not cfg.get(C.CONF_DHW_LEGIONELLA_ENABLED):
            el_bad += 1
        if cfg.get(C.CONF_DHW_FREE_DISINFECTION_ENABLED) and not cfg.get(C.CONF_DHW_LEGIONELLA_ENABLED):
            fr_bad += 1
        for sw in shipped_off + shipped_on:
            if cfg.get(getattr(C, sw), False):
                sw_on[sw] += 1
            else:
                sw_off[sw] += 1
    out["switch_on_counts"] = dict(sw_on)
    out["switch_off_counts"] = dict(sw_off)
    out["grid_fee_mode_counts"] = dict(grid_fee_counts)
    out["companion_clobber"] = {"elastic_on_leg_off": el_bad, "free_on_leg_off": fr_bad}
    print(f"\nCompanion check: elastic_on_leg_off={el_bad}, free_on_leg_off={fr_bad}")
    print("Resolved grid_fee_mode counts:", dict(grid_fee_counts))
    print("\nSwitch ON / OFF counts across houses (after preconditions + companions + form gate):")
    for sw in shipped_off:
        print(f"  [shipped off] {sw:40s} on={sw_on[sw]:3d} off={sw_off[sw]:3d}")
    for sw in shipped_on:
        print(f"  [shipped on ] {sw:40s} on={sw_on[sw]:3d} off={sw_off[sw]:3d}")

    print("\nDay counts:", dict(Counter(r["day"] for r in rows)))
    print("Hot water counts:", dict(Counter(r["hot_water"] for r in rows)))
    print("Buffer counts:", dict(Counter(r["buffer"] for r in rows)))
    print("House size counts:", dict(Counter(r["house_size"] for r in rows)))
    print("Climate counts:", dict(Counter(r["climate"] for r in rows)))
    print("Cell (layout, buffer) counts:", dict(sorted(Counter((r["layout"], r["buffer"]) for r in rows).items())))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
