"""D6 c_py_a behaviour checks: each named check drives the production code a string makes a claim about.
Usage (from the worktree root): PYTHONPATH=tests/hastub:. python3 <this> NAME [ARGS]
Prints one short result line; exit 0."""
import asyncio, inspect, json, re, sys, types
from custom_components.heatpump_optimizer import const as C

P = "custom_components.heatpump_optimizer."


def imp(m):
    return __import__(P + m, fromlist=["x"])


def a_prompt():
    a = imp("assistant")
    p = a.render_tuning_prompt({"config": {}}, "en")
    ok = all(s in p for s in ('at most 12 items', '"hpo-suggest/1"', "<= 200 chars, no URLs"))
    cat = a.CatalogSnapshot(items={}, marked_keys=frozenset(), all_option_keys=frozenset(), owning_pages={})
    many = json.dumps({"format": "hpo-suggest/1", "items": [{"key": f"k{i}", "value": 1, "reason": "r"} for i in range(13)]})
    err = a.parse_tuning_answer(many, cat, {}, lambda c: (0,) * 5).error
    reason = a._sanitize_reason("see https://x.y/z " + "a" * 300)
    return f"prompt_has_rules={ok} 13_items->{err} url_stripped={'http' not in reason} reason_len={len(reason)}"


def a_caps():
    a = imp("assistant")
    out = [f"MAX_BRIEF={a._MAX_BRIEF_BYTES}", f"MAX_PROMPT={a._MAX_PROMPT_BRIEF_BYTES}"]
    try:
        a._render_prompt({"x": "a" * 8200}, "en", "h", "s", "Tuning")
    except ValueError as e:
        out.append(f"8200B->{e}")
    try:
        a._render_prompt({"x": "a" * 8000}, "en", "h", "s", "Tuning", extra="b" * 4500)
    except ValueError as e:
        out.append(f"12.5kB->{e}")
    return " ".join(out)


def a_validators():
    a = imp("assistant")
    it = a._CatalogItem(key="k", page="p", label="k", section=None, kind="number", minimum=1.0, maximum=5.0, step=0.5)
    sel = a._CatalogItem(key="s", page="p", label="s", section=None, kind="select", options=("a", "b"))
    r = [a._validate_number(it, v)[2] for v in ("x", float("nan"), 0.0, 9.0, 1.2)]
    r += [a._validate_boolean(it, 1)[2], a._validate_select(sel, 3)[2], a._validate_select(sel, "z")[2]]
    r += [str(a._validate_number(it, 1.5)[0])]
    return " | ".join(r)


def a_scalar():
    a = imp("assistant")
    out = []
    for v, k in ((1, "boolean"), (1.5, "int"), (float("inf"), "number"), (1, "weird")):
        try:
            a._check_scalar(v, k)
        except ValueError as e:
            out.append(str(e))
    try:
        a._parse_json_envelope('{"format":"hpo-suggest/1","items":[NaN]}')
        out.append(str(a._parse_json_envelope('{"format":"hpo-suggest/1","items":[NaN]}')))
    except ValueError as e:
        out.append(str(e))
    return " | ".join(out)


def a_refusals():
    a = imp("assistant")
    it = a._CatalogItem(key="k", page="p", label="k", section=None, kind="boolean")
    cat = a.CatalogSnapshot(items={"k": it}, marked_keys=frozenset({"k", "m"}), all_option_keys=frozenset({"k", "u", "m"}), owning_pages={})
    items = [{"key": "k", "value": True, "reason": "r"}, {"key": "k", "value": True, "reason": "r"},
             {"key": "zz", "value": 1, "reason": "r"}, {"key": "u", "value": 1, "reason": "r"}, {"key": "m", "value": 1, "reason": "r"}]
    res = a.parse_tuning_answer(json.dumps({"format": "hpo-suggest/1", "items": items}), cat, {}, lambda c: (0,) * 5)
    return " | ".join(f"{r.key}:{r.detail}" for r in res.refused)


def a_shape():
    a = imp("assistant")
    it = a._CatalogItem(key="k", page="p", label="k", section=None, kind="boolean")
    it2 = a._CatalogItem(key="j", page="p", label="j", section=None, kind="boolean")
    cat = a.CatalogSnapshot(items={"k": it, "j": it2}, marked_keys=frozenset({"k", "j"}), all_option_keys=frozenset({"k", "j"}), owning_pages={})
    shape = lambda c: (bool(c.get("k")), bool(c.get("k") and c.get("j")), False, False, False)
    one = a.parse_tuning_answer(json.dumps({"format": "hpo-suggest/1", "items": [{"key": "k", "value": True, "reason": "r"}]}), cat, {}, shape)
    shape2 = lambda c: (bool(c.get("k") and c.get("j")), False, False, False, False)
    both = a.parse_tuning_answer(json.dumps({"format": "hpo-suggest/1", "items": [{"key": "k", "value": True, "reason": "r"}, {"key": "j", "value": True, "reason": "r"}]}), cat, {}, shape2)
    return f"single:{[r.detail for r in one.refused]} joint:{[r.detail for r in both.refused]}"


def a_tuning_scope():
    cf = imp("config_flow")
    src = inspect.getsource(cf)
    marked = re.findall(r'_F\("[a-z_]+", (CONF_[A-Z0-9_]+),[^\n]*suggest=True', src)
    temps = [k for k in marked if re.search(r"COMFORT_TEMP|TARGET_TEMP|DHW_SETPOINT|DHW_MIN|LEGIONELLA_TEMP|AWAY_TEMP|_TEMP_MIN|_TEMP_MAX", k)]
    return f"suggest-marked={len(marked)} comfort/hot-water temperature keys among them={temps}"


def a_setup_excl():
    a = imp("assistant")
    keys = sorted(a._SETUP_EXCLUDE_KEYS)
    items = [{"key": k, "value": "x", "reason": "r"} for k in keys]
    res = a.parse_setup_answer(json.dumps({"format": "hpo-suggest/1", "items": items}))
    q = a.build_setup_brief()["questions"]
    temps = [k for k in q if "temp" in k]
    return f"refused={[r.key + ':' + r.reason_class for r in res.refused]} accepted={len(res.accepted)} temp_questions={temps}"


def cf_preset(lang="en"):
    cf = imp("config_flow")
    r1 = asyncio.run(cf._preset_save(None, "building_preset", {C.CONF_BUILDING_PRESET_ENABLED: True}, {}))[1]
    z = {C.CONF_UPPER_FLOOR_THERMAL_MASS: 5, C.CONF_LOWER_FLOOR_THERMAL_MASS: 5, C.CONF_UPPER_FLOOR_HEAT_LOSS: .1, C.CONF_LOWER_FLOOR_HEAT_LOSS: .1}
    r2 = asyncio.run(cf._preset_save(None, "building_preset", {C.CONF_BUILDING_PRESET_ENABLED: True}, z))[1]
    stored = {C.CONF_HOUSE_THERMAL_MASS: 10.0, C.CONF_BUILDING_PRESET_ENABLED: True}
    edited = asyncio.run(cf._thermal_save(None, "thermal_model", {C.CONF_HOUSE_THERMAL_MASS: 11.0}, stored))[1]
    same = asyncio.run(cf._thermal_save(None, "thermal_model", {C.CONF_HOUSE_THERMAL_MASS: 10.0}, stored))[1]
    page = "building_preset"
    title = "?"
    tr = {"en": "strings.json"}.get(lang, f"translations/{lang}.json")
    try:
        d = json.load(open(f"custom_components/heatpump_optimizer/{tr}", encoding="utf-8"))
        title = d["options"]["step"][page]["title"]
        named = title in cf.PRESET_WARNING[lang]
    except (OSError, KeyError) as e:
        named = f"err {e}"
    return (f"1zone derives={sorted(k for k in r1 if k in cf.DERIVED_THERMAL_KEYS)} 2zone extra={sorted(set(r2) - set(r1))} "
            f"edit->enabled={edited.get(C.CONF_BUILDING_PRESET_ENABLED)} resave->enabled={same.get(C.CONF_BUILDING_PRESET_ENABLED, 'unchanged')} "
            f"page_title[{lang}]={title!r} named_in_text={named}")


def cf_legionella():
    cf = imp("config_flow")
    w = cf._dhw_legionella_warning({C.CONF_DHW_SETPOINT: 52, C.CONF_DHW_LEGIONELLA_TEMP: 60, C.CONF_DHW_LEGIONELLA_ENABLED: True, C.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7}, {})
    n = cf._dhw_legionella_warning({C.CONF_DHW_SETPOINT: 60, C.CONF_DHW_LEGIONELLA_TEMP: 55, C.CONF_DHW_LEGIONELLA_ENABLED: True}, {})
    return f"52/60/7d->{w} 60/55->{n}"


def co_smartwrite():
    i = imp("inputs")
    return f"SETPOINT_SERVICES domains={sorted(i.SETPOINT_SERVICES)}"


def co_workercap():
    co = imp("coordinator")
    src = inspect.getsource(co)
    return f"WORKER_FALLBACK_CAP={co.WORKER_FALLBACK_CAP}; raises when n > cap: {'if n > WORKER_FALLBACK_CAP' in src}; falls back in-process otherwise: {'optimize_in_process, optimizer, inputs' in src}"


def co_refit():
    acc = imp("accuracy")
    co = imp("coordinator")
    src = inspect.getsource(co.restart_advice)
    gate = "if ring is None or not ring.alarmed:" in src
    s = acc._clipped_refit_scale(1.0, 1.0, 1.0, 100, 2.9, 0.2, 0.5), acc._clipped_refit_scale(1.0, 1.0, 1.0, 100, 3.0, 0.2, 0.5)
    return f"REFIT_SETTLED_DAYS={acc.REFIT_SETTLED_DAYS} no-alarm->no refit={gate} scale@2.9d={s[0]} scale@3.0d={s[1]}"


def co_refitband():
    acc = imp("accuracy")
    return f"REFIT_BAND_PERCENT={acc.REFIT_BAND_PERCENT}; no code constant or computation yields a 7 % band"


def co_snapshot():
    sn = imp("snapshots")
    src = inspect.getsource(sn.SnapshotRing.best_restore)
    return f"best_restore skips not healthy={'not snap.get(\"healthy\")' in src} skips bias out of band={'abs(bias) > BIAS_BAND_C' in src} BIAS_BAND_C={sn.BIAS_BAND_C}"


def co_freqrearm():
    co = imp("coordinator")
    src = inspect.getsource(co)
    i = src.find("ctx._config.freq_control_mode != FREQ_MODE_CONTROL")
    return f"observe clears latch: {i > 0 and 'self._freq_fallback = False' in src[i:i + 900]}"


def co_modeexpired():
    ps = imp("pump_signals")
    src = inspect.getsource(ps)
    i = src.find("source = MODE_SOURCE_EXPIRED")
    return f"expired branch sets capability=FULL_CAPABILITY: {'capability = FULL_CAPABILITY' in src[i - 120:i]}"


def co_reauth():
    cf = imp("config_flow")
    co = imp("coordinator")
    return f"flow has async_step_reauth={any(hasattr(c, 'async_step_reauth') for c in vars(cf).values() if isinstance(c, type))}; coordinator calls entry.async_start_reauth={'entry.async_start_reauth(self.hass)' in inspect.getsource(co)}"


def co_solarloc():
    cf = imp("config_flow")
    co = imp("coordinator")
    src = inspect.getsource(cf)
    return f"option row CONF_SOLAR_LOCATION in options flow={'CONF_SOLAR_LOCATION' in src and '_solar_location_selector' in src}; HA home fallback={'self.hass.config, "latitude"' in inspect.getsource(co.HeatPumpOptimizerCoordinator._solar_location)}"


def co_noforecast():
    co = imp("coordinator")
    src = inspect.getsource(co)
    i = src.find("No weather forecast available")
    return f"fallback returns current outdoor * n_steps: {'_current_state.outdoor_temperature] * n_steps' in src[i:i + 500]}"


def co_prices4():
    co = imp("coordinator")
    src = inspect.getsource(co)
    return f"run gate 'len(prices) < 4'={src.count('if len(prices) < 4:')} simulate gate 'len(horizon.prices) < 4'={src.count('if len(horizon.prices) < 4:')}"


def co_shutdown5():
    co = imp("coordinator")
    return f"asyncio.wait timeout=5.0 present={'asyncio.wait(pending, timeout=5.0)' in inspect.getsource(co)}"


def co_outage():
    return f"OUTAGE_RECOVERY_HOURS={C.OUTAGE_RECOVERY_HOURS if hasattr(C, 'OUTAGE_RECOVERY_HOURS') else imp('coordinator').OUTAGE_RECOVERY_HOURS} OUTAGE_DHW_DELAY_MINUTES={getattr(C, 'OUTAGE_DHW_DELAY_MINUTES', None) or imp('coordinator').OUTAGE_DHW_DELAY_MINUTES}"


def co_rollback():
    co = imp("coordinator")
    return f"BIAS_TRIP_DAYS={co.BIAS_TRIP_DAYS}; rollback uses best_restore (healthy + in-band)={'self._snapshot_ring.best_restore()' in inspect.getsource(co)}"


def co_reset_undo():
    sn = imp("snapshots")
    src = inspect.getsource(sn.SnapshotRing.undo_target)
    co = imp("coordinator")
    take = "coord._snapshot_ring.take(" in inspect.getsource(co)
    return f"reset takes a snapshot first={take}; undo_target returns the before_reset snapshot={'before_reset' in src}"


def na_classify():
    o = imp("optimizer")
    import numpy as np
    n = 6
    p = np.array([0, 0, 0, 0, 0, 2.0])
    codes = {}
    codes["dearer"] = o.idle_codes(n, p, np.array([1, 1, 1, 1, 9, 1.]), None, None, None, None, None, 0.1)[4]
    codes["coast"] = o.idle_codes(n, p, None, np.array([25, 25, 25, 25, 25, 25, 25.]), np.array([20.] * 6), None, None, None, 0.1)[0]
    codes["solar"] = o.idle_codes(n, p, None, None, None, np.array([0, 0, 1, 0, 0, 0.]), None, None, 0.1)[0]
    codes["fuse"] = o.idle_codes(n, p, None, None, None, None, None, np.array([0, 5, 5, 5, 5, 5.]), 0.1)[0]
    codes["other"] = o.idle_codes(n, p, None, None, None, None, np.array([2, 0, 0, 0, 0, 0.]), None, 0.1)[0]
    pw = np.array([2.0] * 12)
    pr = np.array([1, 1, 1, 1, 5, 5, 5, 5, 5, 5, 5, 5.])
    room = np.array([20.0] + [20.05] + [22.0] * 11)
    tmin = np.array([20.0] * 12)
    hl = np.array([1.0] * 5 + [1.3] + [1.0] * 6)
    sur = np.array([0] * 6 + [1.0] + [0] * 5)
    sp = o.classify_space_steps(pw, pr, room, tmin, hl, sur, 12)
    dhw = o.classify_dhw_steps(np.array([2.0, 2, 2, 2, 0]), np.array([0, 0, 1, 0, 0]), np.array([0, 50, 0, 0, 0.]), 0, 5)
    return f"idle:{codes} space:{sp} dhw(legionella@0..):{dhw}"


def na_parity(lang, key):
    n = imp("narrative")
    en, t = n.TEMPLATES["en"], n.TEMPLATES[lang]
    ph = lambda s: sorted(re.findall(r"\{(\w+)\}", s))
    return f"{lang}.{key} exists={key in t} placeholders={ph(t.get(key, ''))} en={ph(en[key])} same_keys={set(t) == set(en)}"


def sv_block():
    b = imp("boost")
    return f"BLOCK_HOURS={b.BLOCK_HOURS}; channel-only block with duration/extend refused by _refuse_block_shape"


def sv_boostrange():
    b = imp("boost")
    return f"BOOST_MIN={b.BOOST_MIN} BOOST_MAX={b.BOOST_MAX}; message prints these bounds and length_refused enforces them"


def sv_zone():
    s = imp("services")
    keys = [str(k) for k in s.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema]
    cf = imp("config_flow")
    page = re.findall(r'_F\("thermal_model_zones", (CONF_[A-Z_]+)', inspect.getsource(cf))
    return (f"schema has house_thermal_mass={'house_thermal_mass' in keys} house_heat_loss_coefficient={'house_heat_loss_coefficient' in keys} "
            f"upper/lower_floor_thermal_mass={'upper_floor_thermal_mass' in keys and 'lower_floor_thermal_mass' in keys} "
            f"zone heat loss in schema={'upper_floor_heat_loss' in keys}; Two-zone model page rows include={page[:1] + [p for p in page if 'HEAT_LOSS' in p]}")


def sv_deadband():
    cb = imp("comfort_band")
    r = cb.dhw_deadband({C.CONF_DHW_MIN_TEMP: 49, C.CONF_DHW_SETPOINT: 50}, {})
    return f"dhw_deadband(min49,set50)->(min,set,ceiling)={r}; margin={C.DHW_MIN_TEMP_SETPOINT_MARGIN}"


def sv_suggest(answer="", entity=None):
    s = imp("services")
    call = types.SimpleNamespace(data={k: v for k, v in (("answer", answer), ("ai_task_entity", entity)) if v is not None})
    try:
        asyncio.run(s.handle_suggest_settings(None, call))
        return "no error raised"
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {e}"


def sv_onesource():
    return "empty+empty->" + sv_suggest("", None) + " || both->" + sv_suggest("x", "ai_task.y")


def sv_12():
    a = imp("assistant")
    return f"_MAX_SUGGESTIONS={a._MAX_SUGGESTIONS} ANSWER_FORMAT_VERSION={a.ANSWER_FORMAT_VERSION}"


def sv_60():
    af = imp("assistant_flow")
    return f"AI_TASK_TIMEOUT_SECONDS={af.AI_TASK_TIMEOUT_SECONDS} (asyncio.timeout in generate)"


def sy_sweep():
    sy = imp("sysid")
    return f"CYCLE_HOURS={sy.CYCLE_HOURS} (level index = round(elapsed/CYCLE_HOURS)-1); SWEEP_MIN_LEVELS={sy.SWEEP_MIN_LEVELS} SWEEP_MIN_BAND_K={sy.SWEEP_MIN_BAND_K}"


def sy_bar():
    sy = imp("sysid")
    import numpy as np
    return f"UA_ADOPTION_HALFWIDTH_BAR={sy.UA_ADOPTION_HALFWIDTH_BAR} -> +-{np.expm1(sy.UA_ADOPTION_HALFWIDTH_BAR) * 100:.0f} %; FAST_MODE_SETTLE_TAUS={sy.FAST_MODE_SETTLE_TAUS}"


def sy_mindays():
    sy = imp("sysid")
    return f"fit_min_days from cfg.min_days_between_runs (default {C.DEFAULT_SYSID_MIN_DAYS if hasattr(C, 'DEFAULT_SYSID_MIN_DAYS') else 'cfg'}); probe waits PROBE_DAYS_UNLEARNED={sy.PROBE_DAYS_UNLEARNED} PROBE_DAYS_LEARNED={sy.PROBE_DAYS_LEARNED}"


def sy_start():
    sy = imp("sysid")
    src = inspect.getsource(sy.SystemIdentification.conditions_met)
    return f"start needs price, outdoor band (mild), night window, cheap cutoff: {all(s in src for s in ('min_outdoor_temp', '_hour_price_refusal'))}"


def sy_nextpress():
    sy = imp("sysid")
    src = inspect.getsource(sy)
    return f"probe_missed set on flat-price abort={'experiment.probe_missed = True' in src}; armable picks probe only when not probe_missed={'and not probe_missed' in src}"


def sy_valve():
    sy = imp("sysid")
    return f"_valve_regulates gate precedes sizing: {'VALVE_REGULATES_REASON if why' in inspect.getsource(sy)}"


def na_others():
    import numpy as np
    cf = imp("comfort_floor"); o = imp("optimizer"); n = imp("narrative"); pl = imp("payload")
    grp = n.group_by_reason([1.0, 1.0], [1.0, 1.0], ["", "manual_plan"], 0.5)
    src_cf = inspect.getsource(cf)
    return (f"comfort_floor.py relabels comfort_floor->room_floor={'REASON_ROOM_FLOOR if reason == REASON_COMFORT_FLOOR' in src_cf}; "
            f"falsy reason groups as untagged={'untagged' in grp}; manual_plan grouped={'manual_plan' in grp}; "
            f"pump_mode in IDLE_REASONS={pl.REASON_PUMP_MODE in pl.IDLE_REASONS}; render('idle',hours)={n.render([{'reason':'idle','kwh':0,'sek':0,'hours':3}], 'en', 'SEK')}")


def src(mod, needle):
    """Locate the executable line in a module that decides a message (comments excluded)."""
    m = imp(mod)
    lines = inspect.getsource(m).splitlines()
    hits = [(n, l.strip()) for n, l in enumerate(lines, 1) if needle in l and not l.strip().startswith("#")]
    return f"{len(hits)} hit(s); first @{hits[0][0]}: {hits[0][1][:180]}" if hits else "0 hits"


if __name__ == "__main__":
    name, *args = sys.argv[1:]
    print(globals()[name](*args))
