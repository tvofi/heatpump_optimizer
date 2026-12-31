"""usage: python3 night_probe.py <worktree>"""
import sys
sys.path.insert(0, sys.argv[1] + "/tests")
import harness  # noqa: E402,F401  (hastub + custom_components, as the tests do)
from dataclasses import replace
from heatpump_optimizer import zone_solver as zs
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.zone_groups import ZoneGroupSpec as Spec, serialize_zone_groups as stored, deserialize_zone_groups as load
print("zone_solver from", zs.__file__)

FIELDS = ("comfort_temp_night", "comfort_temp_night_weekend", "holiday_comfort_night")
def row(off, wkn, label, zone):
    cfg = OptimizationConfig(min_temp=20.0, night_min_offset=off, comfort_temp_day=21.0, comfort_temp_day_weekend=21.0,
                             comfort_temp_night=20.0, comfort_temp_night_weekend=wkn, holiday_comfort_night=16.0)
    out = zs.own_figures(cfg, zone, None, ())
    import inspect
    args = (cfg, zone, out) if len(inspect.signature(zs._zone_fields).parameters) == 3 else (cfg, out)
    z = replace(cfg, **zs._zone_fields(*args))
    print(f"off={off} house_wk_night={wkn} {label:30} own_figures.min_temp={out.get('min_temp')} "
          f"own={[out.get(f) for f in FIELDS]} config.min_temp={z.min_temp} config={[getattr(z, f) for f in FIELDS]} "
          f"night_bound={z.get_temp_bounds(3.0)[0]}")

print("night fields order:", FIELDS)
for off in (0.5, 1.0):
    for n in (19.5, 19.0):
        row(off, 20.0, f"min_c=20 day=21 night={n}", zs.ZoneComfort("g", min_c=20.0, day_c=21.0, night_c=n))
        row(off, 20.0, f"min_c=None day=21 night={n}", zs.ZoneComfort("g", day_c=21.0, night_c=n))
    row(off, 20.0, "min_c=None, no figures", zs.ZoneComfort("g"))
    # storable group (night_c >= min_c); the house's weekend night is under the group minimum
    row(off, 19.5, "min_c=20 day=21 night=20", zs.ZoneComfort("g", min_c=20.0, day_c=21.0, night_c=20.0))
    row(off, 19.5, "min_c=20, no night figure", zs.ZoneComfort("g", min_c=20.0, day_c=21.0))

print("-- stored-group validation")
for n in (20.0, 19.5, 19.0):
    try:
        load(stored([Spec("a", "a", comfort_min_c=20.0, comfort_day_c=21.0, comfort_night_c=n)]))
        print(f"min_c=20 night_c={n}: accepted")
    except ValueError as err:
        print(f"min_c=20 night_c={n}: {err}")

# The branch's own zone checks (tests/features_model.py)
def check(name, ok, got):
    print("PASS" if ok else "FAIL", name, "" if ok else f"got {got}")
print("-- branch checks")
zones = zs.zone_configs(OptimizationConfig.from_mapping({
    "night_min_offset": 1.3, "zone_groups": stored([Spec("a", "a"), Spec("b", "b", comfort_min_c=16.0)])}))
got = [z.night_min_offset for z in zones]
check("every zone group's configuration carries the house's night_min_offset", got == [1.3, 1.3], got)
gz = zs.zone_configs(OptimizationConfig.from_mapping({
    "min_temperature": 19.0, "comfort_temp_night": 18.6, "comfort_temp_day": 18.6, "night_min_offset": 0.5,
    "zone_groups": stored([Spec("a", "a"), Spec("b", "b", comfort_night_c=18.5, comfort_day_c=18.6),
                           Spec("c", "c", comfort_night_c=17.0), Spec("d", "d", comfort_min_c=19.0)])}))
got = [z.comfort_temp_night for z in gz]
check("zone groups without own minimum keep the minimum floor for own night figures; own minimum floors house night [_no_group_nights == [18.6, 19.0, 19.0, 19.0]]", got == [18.6, 19.0, 19.0, 19.0], got)
got = [z.comfort_temp_day for z in gz]
check("a zone group's day figure is still kept at the minimum [_no_group_days == [18.6, 19.0, 18.6, 19.0]]", got == [18.6, 19.0, 18.6, 19.0], got)
cfg = OptimizationConfig(min_temp=19.0, night_min_offset=0.5, comfort_temp_day=19.5, comfort_temp_day_weekend=19.0,
                         comfort_temp_night=19.5, comfort_temp_night_weekend=19.0)
res = {z.group_id: zs.own_figures(cfg, z, None, ()) for z in (
    zs.ZoneComfort("wk", min_c=19.0, night_c=19.0), zs.ZoneComfort("ev", min_c=19.0, night_c=18.5),
    zs.ZoneComfort("low", min_c=19.0, night_c=17.0), zs.ZoneComfort("day", min_c=19.0, day_c=18.6),
    zs.ZoneComfort("day_wk", min_c=19.0, day_c=19.0), zs.ZoneComfort("max_only", max_c=18.0, night_c=17.0))}
parts = (("wk", "comfort_temp_night", 19.0), ("wk", "comfort_temp_night_weekend", 18.5), ("ev", "comfort_temp_night", 18.5),
         ("low", "comfort_temp_night", 18.5), ("day", "comfort_temp_day", 19.0), ("day_wk", "comfort_temp_day_weekend", 19.0),
         ("max_only", "comfort_temp_night", 17.5))
bad = [f"_no_own_res[{g!r}][{f!r}] == {w} is {res[g][f]}" for g, f, w in parts if res[g][f] != w]
check("own_figures lowers night everyday and weekend bounds by night_min_offset only when min_c is stored, never day", not bad, bad)
