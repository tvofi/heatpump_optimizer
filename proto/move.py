"""The prototype's mechanical move: ROOT's coordinator.py loses the thermal-learning store's owner to thermal_learning.py."""
import ast, re, sys
P = sys.argv[1] + "/custom_components/heatpump_optimizer/"
src = open(P + "coordinator.py").read()
L = src.split("\n")
tree = ast.parse(src)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizerCoordinator")
D = {}
for body in (tree.body, cls.body):
    for n in body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            D[n.name] = (min([n.lineno] + [d.lineno for d in n.decorator_list]), n.end_lineno, body is cls.body)
kill = set()
def take(name):
    a, b, _ = D[name]
    kill.update(range(a, b + 1))
    return "\n".join(L[a - 1:b])
# --- names
OWN = """buffer_cooling_rate buffer_cooling_samples last_buffer_temp_sample last_buffer_sample_time buffer_heating_since_sample
house_heat_loss_scale house_heat_loss_samples last_house_sample_time last_house_sample splits cop_baseline cop_health_cusum cop_scale
cop_samples measured_cop vent_cusum capacity_envelope solar_aperture internal_gains_profile curve_learner freq_map flow_bias""".split()
PRIVATE = set("last_buffer_temp_sample last_buffer_sample_time buffer_heating_since_sample last_house_sample_time last_house_sample".split())
METH = {  # old: new
 "_async_load_thermal_learning": "async_load", "_async_save_thermal_learning": "async_save", "_thermal_learning_payload": "payload",
 "_async_learn_interval": "async_learn", "_async_learn_buffer_cooling": "async_learn_buffer", "_track_curve_comfort": "track_comfort",
 "_load_scalar_learners": "_load_scalars", "_load_t4b_learners": "_load_folds", "_apply_cop_scale": "_apply_cop_scale",
 "_apply_buffer_cooling_rate": "_apply_buffer_rate", "_apply_house_heat_loss_scale": "_apply_house_scale", "_void_heat_loss_learners": "_void",
 "_heat_loss_anchors": "_anchors", "_buffer_cooling_bounds": "_buffer_bounds", "_close_fabric_interval": "_close_interval",
 "_async_learn_house_heat_loss": "_async_learn_house", "_learn_measured_cop": "_learn_cop", "_fold_measured_cop": "_fold_cop",
 "_fold_cop_evidence": "_fold_cop_evidence", "_cop_reference_curve": "_cop_reference", "_observe_cop_health": "_observe_cop_health",
 "_fold_capacity_envelope": "_fold_capacity", "_fold_solar_aperture": "_fold_aperture", "_fold_internal_gains": "_fold_gains",
}
HELP = {
 "_fold_flow_lift": "fold_flow_lift", "_interval_measured_heat_kw": "measured_heat_kw", "_replay_interval": "_replay_interval",
 "_closed_carrying_lower_zone": "_closed_interval", "_space_interval": "_space_interval", "_propagated_slab": "_propagated_slab",
 "_space_evidence": "space_evidence", "_store_admitted": "_store_admitted", "_replay_gate": "_replay_gate",
 "_async_earn_heat_basis": "_async_earn_basis", "_replay_fabric": "_replay_fabric", "_async_learn_splits": "_async_learn_splits",
 "_apply_split": "_apply_split", "_reanchor_heat_loss": "_reanchor", "_async_learn_heat_span": "_async_learn_span", "_watch_lift": "_watch_lift",
}
FREE = {"_stored_learner", "_storable_sample_count", "_at_least", "_learned_pair", "_learned_pairs", "_refuses_non_finite", "_replay_step", "FabricInterval"}
PORT = {"_commanded_split": "commanded_split", "_commanded_power": "commanded_power", "_interval_space_power": "space_power",
 "_learning_frozen": "frozen", "_current_weather": "weather", "_raise_cop_issue": "raise_cop_issue", "_refresh_model_corrections": "refresh_corrections"}
VALUE = {"_thermal_model": "model", "_measured_power": "measured_power", "_pump_signals": "signals", "_immersion_active": "immersion_active",
 "_current_action": "action", "_accuracy.draw": "draw", "_learner_freezes": "freezes", "_defrost_window": "defrost_window"}
def body(t):
    t = re.sub(r"\bcoord\b", "self", t)
    t = t.replace("self: Any, ", "self, ").replace("(self: Any)", "(self)").replace("\n    self: Any,", "\n    self,")
    # the hubs: one read each, bound where the old text bound ctx
    t = re.sub(r"\(ctx := _ctx_of\(self\)\)\._config, ctx\._thermal_params", "self._ports.config(), self._ports.params()", t)
    HUBS = {"_config": "config", "_thermal_params": "params", "_current_state": "state", "_opt_config": "opt_config"}
    m = re.search(r'^( *)ctx = (_ctx_of\(self\)|getattr\(self, "_ctx", self\))\n', t, re.M)
    if m:
        used = [h for h in HUBS if re.search(r"\bctx\." + h + r"\b", t)]
        alias = {h: "ctx_" + HUBS[h] for h in used}
        t = t.replace(m.group(0), "".join(f"{m.group(1)}{alias[h]} = self._ports.{HUBS[h]}()\n" for h in used), 1)
        for h in used: t = re.sub(r"\bctx\." + h + r"\b", alias[h], t)
    if "ctx, opening, opened_at = _ctx_of(self)," in t:
        t = t.replace("ctx, opening, opened_at = _ctx_of(self),", "ctx_config, ctx_params, ctx_state, opening, opened_at = self._ports.config(), self._ports.params(), self._ports.state(),")
        for h, n in HUBS.items(): t = re.sub(r"\bctx\." + h + r"\b", "ctx_" + n, t)
    for h, n in HUBS.items():
        t = re.sub(r'(_ctx_of\(self\)|getattr\(self, "_ctx", self\))\.' + h + r"\b", f"self._ports.{n}()", t)
    for o, n in METH.items(): t = re.sub(r"\bself\." + o + r"\b", "self." + n, t)
    for o, n in HELP.items(): t = re.sub(r"(?<!def )(?<![\w.`])" + o + r"\(\s*self(, )?", "self." + n + "(", t)
    t = t.replace("functools.partial(_store_admitted, self, split)", "functools.partial(self._store_admitted, split)")
    for o in OWN:
        t = re.sub(r"\bself\._" + o + r"\b", "self." + ("_" if o in PRIVATE else "") + o, t)
    for o, n in PORT.items(): t = re.sub(r"\bself\." + o + r"\b", "self._ports." + n, t)
    for o, n in VALUE.items(): t = re.sub(r"\bself\." + re.escape(o) + r"\b", f"self._ports.{n}()", t)
    t = t.replace('getattr(self, "_house_heat_loss_samples", 0)', "self.house_heat_loss_samples")
    t = t.replace("self._thermal_learning_store", "self.store").replace("self._COP_CURVE_SHARE", "COP_CURVE_SHARE")
    t = t.replace("heat_energy.meter_of(self)", "self._meter")
    t = re.sub(r"rooms\.whole_since\(self, ", "self._ports.rooms_whole_since(", t)
    t = t.replace("rooms.advance(self, ", "self._ports.advance_rooms(").replace("room_source.states_for(self)", "self._ports.room_sources()")
    t = t.replace("room_record.report_of(self)", "self._ports.room_report()").replace("_longest_h(self)", "self._longest_h()").replace("_cop_fold_blocked(self)", "self._ports.draw_distorted()")
    t = re.sub(r"_publish_params\(self, ", "self._ports.publish(", t)
    t = re.sub(r"_await_off_loop\(\s*self\.hass, ", "self._ports.off_loop(", t)
    t = t.replace("self.hass, f\"replay", "self._hass, f\"replay").replace("async_call_held(\n        self, ", "async_call_held(\n        self._ports.held_by, ")
    t = t.replace("await _observe_hybrid_interval(self, interval, opening, prior_at)", "await self._ports.interval_closed(interval, opening, prior_at)")
    t = t.replace("await boost.persist_room_source(self, self.effective_config, throttle=True)", "await self._ports.interval_learned()")
    t = t.replace('_open_loop_plan_value(self._optimization_result, "slab_temp_trajectory", dt_util.now())', "self._ports.planned_slab()")
    t = t.replace("self.target_temperature", "self._ports.target_c()").replace("self._external_heat.state", "self._ports.external_heat()")
    return t
def indent(t): return "\n".join(("    " + x if x.strip() else x) for x in t.split("\n"))
free = [take(n) for n in ["_stored_learner", "_storable_sample_count", "_at_least", "_learned_pair", "_learned_pairs", "_refuses_non_finite", "_replay_step", "FabricInterval"]]
helpers = []
for n in HELP:
    t = body(take(n)); helpers.append(indent(re.sub(r"\bdef " + n + r"\b", "def " + HELP[n], t, count=1)))
methods = []
init = take("_init_thermal_learning")
reset = body(take("async_reset_heat_loss_learners"))
for n in METH:
    t = body(take(n)); methods.append(re.sub(r"\bdef " + n + r"\b", "def " + METH[n], t, count=1))
M = "\n\n".join(methods + [reset.replace("async_reset_heat_loss_learners", "async_reset")] + helpers)
# the load: what is no learner's memory goes to its owner through one port
a = M.index('        raw_events = stored.get("immersion_events")'); b = M.index("        self._load_folds(stored)")
rider_load = M[a:b]; M = M[:a] + "        self._ports.load_memory(stored)\n" + M[b:]
a = M.index('            "immersion_events": list('); b = M.index("            # T4b learners (#17 #36 #53 #2) — all additive")
ride1 = M[a:b]; M = M[:a] + "            **self._ports.memory(),\n" + M[b:]
ride2 = '            "freq_fallback": bool(self._freq_fallback),\n'; assert ride2 in M; M = M.replace(ride2, "")
# the health watch's notice is the coordinator's: one port for both edges
M = M.replace("self._ports.raise_cop_issue(baseline * lift)", "self._ports.cop_watch(baseline * lift)").replace(
    'issues.clear_issue(self.hass, "cop_degradation", self.entry.entry_id)', "self._ports.cop_watch(None)")
HEAD = open(sys.argv[2]).read()
open(P + "thermal_learning.py", "w").write(HEAD.replace("#FREE#", "\n\n\n".join(free)).replace("#METHODS#", M))
# --- what stays
rest = []
skip = kill
for i, x in enumerate(L, 1):
    if i in skip: continue
    rest.append(x)
c = "\n".join(rest)
c = c.replace("self._init_thermal_learning(hass, entry)", "self._init_learned(hass, entry)")
for o, n in METH.items(): c = re.sub(r"\b(self|coord)\." + o + r"\b", r"\1._learned." + n, c)
for o, n in HELP.items(): c = re.sub(r"(?<![\w.`])" + o + r"\((self|coord)(, )?", r"\1._learned." + n + "(", c)
for o in OWN: c = re.sub(r"\b(self|coord)\._" + o + r"\b", r"\1._learned." + o, c)
c = re.sub(r"\b(self|coord)\._thermal_learning_store\b", r"\1._learned.store", c)
c = re.sub(r"zone_learning\.watch_of\(self, ", "zone_learning.watch_of(self._learned, ", c)
c = c.replace("zone_learning.replay_model(coord, ", "zone_learning.replay_model(coord._learned, ")
c = re.sub(r"(?<![\w.])FabricInterval\b", "thermal_learning.FabricInterval", c).replace("replay_kwh(_replay_step,", "replay_kwh(thermal_learning.replay_step,")
c = c.replace("from . import published_plan\n", "from . import published_plan, thermal_learning\n")
open(P + "coordinator.py", "w").write(c)
open(sys.argv[3], "w").write("### LOAD\n" + rider_load + "\n### MEM\n" + ride1 + "\n### INIT\n" + init)
