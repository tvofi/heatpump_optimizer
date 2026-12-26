"""cut.py TREE: the spike's edit. The old one- and two-zone steps go, the zone engine reads one list, `ThermalParameters.zones`."""
import ast, os, re, sys
R = sys.argv[1] + "/custom_components/heatpump_optimizer/"
src = {}
def get(f):
    return src.setdefault(f, open(R + f).read())
def node(f, name):
    for n in ast.walk(ast.parse(get(f))):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name:
            return n
    raise SystemExit(f"{f}: no {name}")
def put(f, name, body=None, keep_doc=True):
    """Replace a function's body, or delete it when body is None."""
    n, L = node(f, name), get(f).splitlines(keepends=True)
    top = (n.decorator_list[0].lineno if n.decorator_list else n.lineno) - 1
    if body is None:
        L[top:n.end_lineno] = []
    else:
        first = n.body[1] if keep_doc and ast.get_docstring(n) and len(n.body) > 1 else n.body[0]
        pad = " " * n.body[0].col_offset
        L[first.lineno - 1:n.end_lineno] = ["".join(pad + b + "\n" if b else "\n" for b in body.strip("\n").split("\n"))]
    src[f] = "".join(L)
def sub(f, a, b, count=1):
    assert get(f).count(a) >= 1, (f, a)
    src[f] = get(f).replace(a, b) if count == 0 else get(f).replace(a, b, count)

T, V, Z, G = "thermal_model.py", "valve_store.py", "zone_physics.py", "zone_groups.py"
for name in ("_simulate_step_single", "_simulate_step_two_zone", "_single_zone_rates", "_two_zone_rates", "_zone_loss", "_substeps_and_loss"):
    put(T, name)
for name in ("single_valve_rates", "two_zone_uas", "two_zone_lift", "two_zone_flow_set", "lift_delivery", "wood_share", "valve_two_zone_delivery",
             "valve_two_zone_batch", "direct_two_zone_excess", "step_two_zone_excess", "valve_flow_set", "source_active"):
    put(V, name)
put(Z, "step_legacy_two_zone")
# the list
sub(T, "    @property\n    def nzone_active(self)", '''    @property
    def zones(self) -> tuple[ZoneGroupSpec, ...]:
        """The house's zones: the stored groups, or the list its one or two zones make."""
        return self.zone_groups or legacy_zone_groups(self)

    @property
    def zone_ratios(self) -> tuple[float, ...]:
        """The learned loss ratio of each of ``zones``."""
        if self.zone_groups:
            return self.zone_loss_ratios
        return (1.0, self.lower_floor_loss_ratio)[:len(self.zones)]

    @property
    def nzone_active(self)''')
# several_zones stays: the layout is read to build the list (slab_fed_direct), so it may not ask the list
put(T, "zone_heat_losses", "return tuple(base * ratio for base, ratio in zip(self.zone_loss_bases, self.zone_ratios))")
put(T, "zone_loss_bases", '''house = (self.upper_floor_heat_loss + self.lower_floor_heat_loss if self.two_zone_enabled
         else self.heat_loss_coefficient)
shares = sum(g.ua_share for g in self.zones)
return tuple(house * g.ua_share / shares for g in self.zones)''')
put(T, "house_heat_loss_base", "return sum(self.zone_heat_losses)")
put(T, "envelope_thermal_mass", "return sum(g.thermal_mass_kwh_per_k for g in self.zones) + sum(g.slab_mass_kwh_per_k for g in self.zones)")
put(T, "flow_target_for_indoor", '''p = self.params
if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not zone_bypasses_valve(p):
    return nzone_flow_set(p, zone_loss(self, [0.0], [0.0]), [outdoor_temp], [indoor_target])[0]
heat_loss = self.effective_heat_loss_coefficient(p.house_heat_loss_base)
design_power = p.max_electrical_power * p.cop_nominal_floored
return mixing_valve.flow_setpoint(
    target_temp=indoor_target,
    outdoor_temp=outdoor_temp,
    heat_loss_coefficient=heat_loss,
    emitter_ua=design_power / p.emitter_design_delta_t_floored,
)''')
put(T, "lower_zone_at_rest", '''p, zones = self.params, zone_arrays(self.params.zones)
air, slab = zone_temperatures(p, state)
pull = zone_loss(self, [wind_speed], [precipitation])[0, 1] * state.outdoor_temperature + zones.conductance[1] @ air + zones.k_slab[1] * slab[1]
free = zones.solar_share[1] * self.compute_solar_gain(state.solar_radiation) + zones.area_share[1] * self.internal_gains_at(hour_of_day)
return float((pull + free) / (zone_loss(self, [wind_speed], [precipitation])[0, 1] + zones.conductance[1].sum() + zones.k_slab[1]))''')
a = get(T); n = node(T, "simulate_step"); seg = "\n".join(a.splitlines()[n.lineno - 1:n.end_lineno])
new = seg[:seg.index("        # Explicit-Euler stability")].replace('''        if self.params.zone_groups:
            return step_implicit_nzone(''', '''        return step_implicit_nzone(''').replace('''                self, state, *_step_horizon(
                    self, electrical''', '''            self, state, *_step_horizon(
                self, electrical''').rstrip()
src[T] = a.replace(seg, new)
put(T, "simulate_trajectory", '''return cast(Tracks, first_row(self.simulate_trajectory_batch(
    initial_state, np.asarray(power_schedule, dtype=float)[None], weather, dt_hours=dt_hours,
    valve_targets=valve_targets, step_hours=step_hours)))''')
put(T, "simulate_trajectory_batch", '''p = self.params
power_arr = np.asarray(power_matrix, dtype=float)
level = power_arr if weather.dhw_power_kw is None else power_arr + weather.dhw_power_kw
run = simulate_nzone(
    self, initial_state, _nzone_pump_heat(self, power_arr, level, weather), weather,
    (power_arr.shape[0], power_arr.shape[1]), dt_hours,
    valve_targets=valve_targets, hours=step_hours, limits=direct_limits(p, dt_hours, held))
return house_tracks(p, initial_state, run, weather.second_source is not None)''')
sub(T, "from .zone_groups import ZoneGroupSpec, legacy_zone_groups, zone_loss", "from .zone_groups import ZoneGroupSpec, legacy_zone_groups, zone_arrays, zone_loss, zone_temperatures")
# the valve
n = node(V, "_valve_draw_circuits")
put(V, "_valve_draw_circuits", '''p = model.params
zones = zone_arrays(p.zones)
ua_k = valve_ua(p) * zones.emitter_share
flow = nzone_flow_set(
    p, zone_loss(model, [wind_speed], [precipitation]), [outdoor_temp], None)[0]
return list(zip(
    ua_k.tolist(), np.where(zones.bypasses_valve, math.inf, flow).tolist(),
    zones.node(*zone_temperatures(p, state)).tolist()))''')
put(V, "valve_top_equilibrium", '''circuits = _valve_draw_circuits(model, state, outdoor_temp, wind_speed, precipitation)
return _nzone_top_equilibrium(
    model, state, circuits, outdoor_temp, zone_loss(model, [wind_speed], [precipitation])[0], solar_radiation)''')
put(V, "zone_bypasses_valve", "return any(group.bypasses_valve for group in p.zones)")
sub(V, "two_tank and (p.two_zone_enabled or p.nzone_active)", "two_tank")
for f in (V, Z, G):
    src[f] = get(f).replace("zone_arrays(p.zone_groups)", "zone_arrays(p.zones)")
# states: two floors open at their own temperatures
sub(G, '''    k = len(p.zone_groups)
''', '''    k = len(p.zones)
    if not p.zone_groups:
        return (np.array([state.upper_floor_temperature, state.lower_floor_temperature] if k == 2 else [state.room_temperature], dtype=np.float64),
                np.full(k, float(state.slab_temperature)))
''')
for f, s in src.items():
    ast.parse(s)
    open(R + f, "w").write(s)
# what the cut left unused goes too, until nothing moves: imports, and functions no file of the package names any more
import glob
def names_in(tree):
    c = {}
    for m in ast.walk(tree):
        k = m.id if isinstance(m, ast.Name) else m.attr if isinstance(m, ast.Attribute) else None
        if k: c[k] = c.get(k, 0) + 1
    return c
CACHE = {}
def used_outside(name):
    """Whether any file of the package names it; a file is parsed again only when its text changed."""
    for g in glob.glob(R + "*.py"):
        text = open(g).read()
        if CACHE.get(g, ("",))[0] != text:
            seen = set()
            for m in ast.walk(ast.parse(text)):
                seen.add(m.id if isinstance(m, ast.Name) else m.attr if isinstance(m, ast.Attribute) else m.value if isinstance(m, ast.Constant) and isinstance(m.value, str) else None)
            CACHE[g] = (text, seen)
        if name in CACHE[g][1]:
            return True
    return False
before = {f: {n.name for n in ast.walk(ast.parse(os.popen(f"git -C {sys.argv[1]} show HEAD:custom_components/heatpump_optimizer/{f}").read())) if isinstance(n, ast.FunctionDef)} for f in (T, V, Z, G)}
gone = True
while gone:
    gone = []
    for f in (T, V, Z, G):
        s = open(R + f).read(); t = ast.parse(s); used = names_in(t); L = s.splitlines(keepends=True); quoted = " ".join(m.value for m in ast.walk(t) if isinstance(m, ast.Constant) and isinstance(m.value, str) and len(m.value) < 80)
        edits = []
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and n.module != "__future__":
                keep = [a for a in n.names if used.get(a.asname or a.name) or re.search(rf"\b{a.name}\b", quoted)
                        or any(re.search(rf"from \.{f[:-3]} import[^\n(]*\b{a.name}\b|from \.{f[:-3]} import \([^)]*\b{a.name}\b", open(g).read()) for g in glob.glob(R + "*.py"))]
                if len(keep) < len(n.names):
                    gone += [f"import {a.name}" for a in n.names if a not in keep]
                    pad = " " * n.col_offset
                    text = f"{pad}from {'.' * n.level}{n.module or ''} import (\n{pad}    " + ", ".join(a.name + (f" as {a.asname}" if a.asname else "") for a in keep) + f",\n{pad})\n" if keep else ""
                    edits.append((n.lineno - 1, n.end_lineno, text))
        if edits:
            for a, b, text in sorted(edits, reverse=True): L[a:b] = [text]
            open(R + f, "w").write("".join(L)); continue
        for n in t.body + [m for c in t.body if isinstance(c, ast.ClassDef) for m in c.body]:
            if isinstance(n, ast.FunctionDef) and n.name in before[f] and not n.name.startswith("__") and not used_outside(n.name):
                gone.append(f"{f}:{n.name}"); src[f] = s; put(f, n.name); open(R + f, "w").write(src[f]); break
    print("pruned", gone)
f = "mixing_valve.py"  # its last reader went with the two-zone step
src[f] = open(R + f).read(); put(f, "emitter_delivery"); open(R + f, "w").write(src[f])
