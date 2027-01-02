"""My own mutants of the group's lines: which of its checks turn red for each. Survivors are named.

    python3 p7_mutants.py <head tree> <work folder> [K/N or "name;name"]        Group: r13-one-engine-end.

Each mutant is one changed line in a copy of custom_components; p7_drive.py runs the group's own checks on it. The null
control is the copy without a change. "base:" mutants put the line back as it was before the group."""
import os
import shutil
import subprocess
import sys

P = "custom_components/heatpump_optimizer"
M = {
    "night floor for nobody": ("zone_solver.py", "night_bottom = bottom if zone.min_c is None or zone.from_house else bottom - config.night_min_offset", "night_bottom = bottom"),
    "night floor for the editor's": ("zone_solver.py", "bottom if zone.min_c is None or zone.from_house else", "bottom if zone.min_c is None else"),
    "night floor without a minimum": ("zone_solver.py", "bottom if zone.min_c is None or zone.from_house else", "bottom if zone.from_house else"),
    "night floor raised": ("zone_solver.py", "else bottom - config.night_min_offset", "else bottom + config.night_min_offset"),
    "day gets the night's bottom": ("zone_solver.py", "(zone.day_c, bottom, _DAY_TARGETS)", "(zone.day_c, night_bottom, _DAY_TARGETS)"),
    "holiday may raise": ("zone_solver.py", "out[holiday] = min(house[holiday], out[everyday])", "out[holiday] = house[holiday]"),
    "weekend not moved": ("zone_solver.py", "{name: min(max(house[name] + moved, low), top) for name in (weekend, *day_only) if name in house}", "{name: min(max(house[name], low), top) for name in (weekend, *day_only) if name in house}"),
    "base: battery by two_zone_enabled": ("battery.py", "if params.two_floors:", "if params.two_zone_enabled:"),
    "base: battery loss": ("battery.py", "loss_kw_per_c=params.house_heat_loss_base * loss_scale", "loss_kw_per_c=params.heat_loss_coefficient * loss_scale"),
    "base: battery mass": ("battery.py", "capacity_kwh_per_c=sum(zone.thermal_mass_kwh_per_k for zone in params.zones)", "capacity_kwh_per_c=params.room_thermal_mass"),
    "base: tank memory": ("tank_memory.py", "buffer_modelled(params.several_zones,", "buffer_modelled(params.two_zone_enabled,"),
    "base: day refusal mass": ("work.py", "sum(zone.thermal_mass_kwh_per_k for zone in params.zones)", "params.room_thermal_mass"),
    "day refusal loss": ("work.py", "emitters.configured_loss(params), sum(", "params.heat_loss_coefficient, sum("),
    "base: split row on by its key": ("learner_progress.py", "key in sensed, count", "key in air, count"),
    "off without its reason": ("learner_progress.py", 'return _status("off", None, frozen[0] if frozen else None, None, learner.samples, None)', 'return _status("off", None, None, None, learner.samples, None)'),
    "base: learner's loss": ("emitter_learning.py", "configured_loss_kw_per_k=float(loss)", "configured_loss_kw_per_k=float(p.heat_loss_coefficient * g.ua_share / sum(one.ua_share for one in groups))"),
    "learner exchanges nothing": ("emitter_learning.py", "exchange_kw_per_k=tuple(map(tuple, zone_arrays(p.zones).conductance.tolist()))", "exchange_kw_per_k=tuple(map(tuple, (0.0 * zone_arrays(p.zones).conductance).tolist()))"),
    "first figure on the floors' loss": ("emitters.py", "want = (p.heat_loss_coefficient * group.ua_share / total_loss)", "want = (configured_loss(p) * group.ua_share / total_loss)"),
    "base: a zone of no loss keeps its part": ("zone_groups.py", "phi = confidence[0], [b * (loss > 0) for b, loss in zip(confidence[1], zones_now)]", "phi = confidence[0], list(confidence[1])"),
    "base: an unknown empty key passes": ("zone_groups.py", "elif _stored(value) != kept or key not in _KEYS:", "elif _stored(value) != kept:"),
    "base: night_low at the minimum": ("zone_groups.py", "group.comfort_min_c - NIGHT_MIN_OFFSET_MAX", "group.comfort_min_c"),
    "groups read as the house": ("zone_groups.py", "return (air if air is not None and len(air) == groups else (room,) * groups,", "return ((room,) * groups,"),
    "a slab tuple of another length": ("zone_groups.py", "slabs if slabs is not None and len(slabs) == groups else (slab,) * groups)", "slabs if slabs is not None else (slab,) * groups)"),
    "upper slab read as the lower": ("zone_groups.py", "(slab if above is None else float(above), slab)", "(slab, slab)"),
    "upper slab made where radiators are": ("zone_groups.py", "with_upper_slab(floors, state).upper_slab_temperature if floors[0] is not None else None", "with_upper_slab(floors, state).upper_slab_temperature"),
    "house slab is the upper": ("zone_groups.py", "return upper, upper if lower is None else lower", "return upper, lower if upper is None else upper"),
    "no only slab above": ("zone_groups.py", "return upper, upper if lower is None else lower", "return upper, lower"),
    "slab kept where there is none": ("zone_groups.py", "slab_temperature=state.slab_temperature if slab_c is None else slab_c,", "slab_temperature=slab_c or 0.0,"),
    "walk starts at the lower slab": ("zone_physics.py", "slab_start = run.slab[0, 0, 0] if upper_slab is slab_track is not None else start.slab_temperature", "slab_start = start.slab_temperature"),
    "track of a house without a slab": ("zone_physics.py", "slab_track = np.full_like(room, start.slab_temperature)", "slab_track = np.full_like(room, 0.0)"),
    "fast step: groups read as the house": ("zone_physics.py", "self.floors, self.nzone_active = floor_slabs(p), p.nzone_active", "self.floors, self.nzone_active = floor_slabs(p), False"),
    "draw: nothing around the valve": ("valve_store.py", "DrawingCircuit(ua, math.inf if around else float(flow_c), node, bend)", "DrawingCircuit(ua, float(flow_c), node, bend)"),
    "draw: over the air": ("valve_store.py", "np.where(on_slab, slab[zone], air[zone]).tolist()", "air[zone].tolist()"),
    "draw: straight": ("valve_store.py", "circuits.bend or (0.0,) * len(zone))]", "(0.0,) * len(zone))]"),
    "draws by circuit, not by zone": ("valve_store.py", "np.bincount(zone, [_circuit_draw([circuit], water_c) for circuit in circuits], len(p.zones))", "np.array([_circuit_draw([circuit], water_c) for circuit in circuits][:len(p.zones)])"),
    "no circuit around the valve": ("valve_store.py", "bypass = np.array(house.direct, dtype=bool)[:, None]", "bypass = np.zeros((len(ecs), 1), dtype=bool)"),
    "quarter: under or at": ("zone_learning.py", "given[zone.place] < QUARTER_EMITTER_SHARE", "given[zone.place] <= QUARTER_EMITTER_SHARE"),
    "quarter: no scale": ("zone_learning.py", "* zone.base_u * params.house_heat_loss_scale * (", "* zone.base_u * ("),
    "quarter: other zone's air": ("zone_learning.py", "air[zone.place] - state.outdoor_temperature))", "air[0] - state.outdoor_temperature))"),
    "quarter: other zone's heat": ("zone_learning.py", "if given[zone.place] < QUARTER_EMITTER_SHARE", "if given[0] < QUARTER_EMITTER_SHARE"),
    "quarter without evidence": ("zone_learning.py", "if not params.emitter_output or not mixing_valve.is_throttling", "if not mixing_valve.is_throttling"),
    "quarter without a valve": ("zone_learning.py", "or not mixing_valve.is_throttling(params.mixing_valve_mode) or len(params.zones) <= 1:", "or len(params.zones) <= 1:"),
    "a split on the first zone's air": ("zone_learning.py", "residual = read[zone.place] - modelled[zone.place]", "residual = read[0] - modelled[0]"),
    "a split opened on the first zone": ("zone_learning.py", "opened[zone.place] - opening.outdoor_temperature, dt_h", "opened[0] - opening.outdoor_temperature, dt_h"),
    "measurable on the first zone": ("zone_learning.py", "not air[z.place] - opening.outdoor_temperature < HOUSE_LOSS_MIN_DELTA", "not air[0] - opening.outdoor_temperature < HOUSE_LOSS_MIN_DELTA"),
    "every zone has a thermometer": ("zone_learning.py", "if (config.lower_floor_temp_entity if key == LOWER else zone.sensor_entity))", "if (config.lower_floor_temp_entity if key == LOWER else True))"),
    "nothing is held": ("zone_learning.py", "return (True, *(key not in held for key in split_keys(params)))", "return (True, *(True for key in split_keys(params)))"),
    "base: the carried house slab stays": ("zone_learning.py", "slab_temperature=end.slab_temperature,", ""),
    "base: the anchor of two floors": ("fabric_learning.py", "ratios = params.zone_ratios if params.nzone_active else (1.0, ratio)", "ratios = (1.0, ratio)"),
    "the house learner reads the last zone": ("fabric_learning.py", "return float(zone_temperatures(params, state)[0][0])", "return float(zone_temperatures(params, state)[0][-1])"),
    "the house learner on the last zone's loss": ("fabric_learning.py", "return params.zone_loss_bases[0], params.zones[0].thermal_mass_kwh_per_k", "return params.zone_loss_bases[-1], params.zones[-1].thermal_mass_kwh_per_k"),
    "base: the slab estimate": ("thermal_learning.py", "is not None and carried.zone_slab_temperatures is not None:", "is not None and carried.zone_slab_temperatures is None:"),
    "no flow per floor": ("optimizer.py", "if not self.model.params.two_floors:", "if True:"),
    "the setup's share": ("presets.py", '"radiator_power_fraction": round(upper_ratio, 2),', '"radiator_power_fraction": round(1.0 - upper_ratio, 2),'),
    "the loss a fit scales": ("emitters.py", "return p.upper_floor_heat_loss + p.lower_floor_heat_loss if p.two_zone_enabled else p.heat_loss_coefficient", "return p.heat_loss_coefficient"),
    "base: weather copied": ("thermal_model.py", "room_kw, _, dhw_alone, _, _) = vars(weather).values()", "room_kw, _, dhw_alone, _, _) = __import__('dataclasses').astuple(weather)"),
}

head, work = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
pick = sys.argv[3] if len(sys.argv) > 3 else "1/1"
shard = pick.split("/") if pick.replace("/", "").isdigit() else None
only = list(M)[int(shard[0]) - 1::int(shard[1])] if shard else pick.split(";")
here = os.path.dirname(os.path.abspath(__file__))


def drive(tree):
    got = subprocess.run([sys.executable, os.path.join(here, "p7_drive.py"), head, tree], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout.splitlines()
    done = [line for line in got if line.startswith("DONE")]
    return [line[5:] for line in got if line.startswith("FAIL")], (done or got[-3:])[-1]


tree = os.path.join(work, f"m{os.getpid()}")
shutil.rmtree(tree, ignore_errors=True)
shutil.copytree(os.path.join(head, "custom_components"), os.path.join(tree, "custom_components"), ignore=shutil.ignore_patterns("__pycache__", "www", "brand", "translations"))
null, said = drive(tree)
print("null control:", said, null, flush=True)
for name, (file, old, new) in M.items():
    if name not in only:
        continue
    path = os.path.join(tree, P, file)
    was = open(path).read()
    if was.count(old) != 1:
        print(f"NOT APPLIED {name}: {was.count(old)} places", flush=True)
        continue
    open(path, "w").write(was.replace(old, new))
    try:
        reds, said = drive(tree)
        reds = [r for r in reds if r not in null]
        print(("killed  " if reds else "SURVIVES") + f" {name}: {len(reds)} red; {said}" + (f"; first: {reds[0][:150]}" if reds else ""), flush=True)
    except subprocess.TimeoutExpired:
        print(f"killed   {name}: no end", flush=True)
    finally:
        open(path, "w").write(was)
shutil.rmtree(tree, ignore_errors=True)
print("END", flush=True)
