"""My mutants: (name, file, old, new). Each runs tests/features_inputs.py in its own copy of the head's code."""
import os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.environ["HOME"]; P="custom_components/heatpump_optimizer/"
M=[
("slot_zone_groups","slot_use.py","len(c.zone_groups) > 1 if c.zone_groups else two_zone_from_config(c)","two_zone_from_config(c)"),
("slot_fire_and_or","slot_use.py","return wood_furnace_on(c) and c.external_heat_detection_enabled","return c.external_heat_detection_enabled"),
("slot_dhw_no_fire","slot_use.py","lambda c: dhw_enabled_from_config(c) or _fire_watched(c)","dhw_enabled_from_config"),
("slot_valve_read_only","slot_use.py","lambda c: mixing_valve.is_throttling(c.get(CONF_MIXING_VALVE_MODE))","lambda c: c.get(CONF_MIXING_VALVE_MODE) == 'smart_read'"),
("slot_freq_true_only","slot_use.py","declared_modulation(c) is not False","declared_modulation(c) is True"),
("slot_value_withheld","inputs.py","        entity_id = entity_id if entity_id is not None else self.config.get(key)\n","        entity_id = entity_id if entity_id is not None else self.config.get(key)\n        if not slot_in_use(self.config, key): entity_id = None\n"),
("silence_all_meters","inputs.py"," or key != CONF_HOUSE_POWER_ENTITY",""),
("silence_steps_strict","inputs.py","abs(self.kw) <= max(","abs(self.kw) < max("),
("silence_stand_at_rest","inputs.py","self.standing = age if abs(kw) > MIN_RUNNING_DRAW_KW else 0.0","self.standing = age"),
("silence_factor_first","inputs.py","self.silence = max(self.silence, self.standing)","self.silence = self.standing"),
("group_first_learns","inputs.py","i > 0 and whole_c(listed, False) is not None","whole_c(listed, False) is not None"),
("group_learn_quorum","inputs.py","i > 0 and whole_c(listed, False) is not None","i > 0 and measured_c(listed, False) is not None"),
("group_all_rooms","inputs.py","[room for room in rooms if room.entity_id in group.rooms]","list(rooms)"),
("pv_row_by_row","pv_forecast.py","    return any(not plausible_kw(","    return all(not plausible_kw("),
("pv_sample_unscaled","pv_forecast.py","[v * scale for _, _, v in rows]","[v for _, _, v in rows]"),
("target_hold_implausible","mixing_valve.py",'if configured or reading.problem != "unavailable":',"if configured:"),
("target_hold_forever","mixing_valve.py","or utc_elapsed_seconds(now, lost) > TARGET_HELD_SECONDS",""),
("target_last_over_typed","mixing_valve.py",'if configured or reading.problem','if reading.problem'),
("cycle_share_any","cycle_draw.py","heard = self._metered_s >= METERED_SHARE *","heard = self._metered_s >= 0.0 *"),
("cycle_silent_counts","cycle_draw.py","            self._kw = None  # refused","            pass  # refused"),
("stove_rating_raises","room_source.py","spec.rated_kw or st.release_kw","max(spec.rated_kw, st.release_kw)"),
("store_zero_unseen","thermal_learning.py","install.measured_heat and not install.heat_counter and heat_energy.hot_water_alone(served)","False"),
("store_zero_no_meter","thermal_learning.py","install.measured_heat and not install.heat_counter and heat_energy.hot_water_alone(served)","heat_energy.hot_water_alone(served)"),
("zones_start_21","zone_learning.py","if state.zone_temperatures is not None or any(t is not None for t, _whole in temps):","if True:"),
("carry_drops_seen","zone_learning.py","if air is not None and seen:","if False:"),
("slab_returns_true","slab_seed.py","is not None:\n        return False","is not None:\n        return True"),
("curve_low_open","flow_lift.py","if not 0.0 <= measured_supply <=","if not 0.0 < measured_supply <="),
("offer_price","scenario_offer.py","raw_price_id = price_feed(cfg)","raw_price_id = cfg.price_entity"),
("dhw_kept","coordinator.py","self._dhw_temperature = dhw.ok_value","self._dhw_temperature = dhw.value if dhw.ok else self._dhw_temperature"),
]
def one(m):
    n,f,a,b=m; d=f"{H}/m/{n}"; src=open(f"{H}/head/{P}{f}").read()
    if src.count(a)!=1: return n,f"ANCHOR {src.count(a)}"
    os.makedirs(f"{H}/m",exist_ok=True); shutil.rmtree(d,ignore_errors=True); subprocess.run(["cp","-al",f"{H}/clean",d],check=True); os.remove(f"{d}/{P}{f}"); open(f"{d}/{P}{f}","w").write(src.replace(a,b))
    r=subprocess.run([sys.executable,"tests/features_inputs.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=900)
    fails=[l.strip()[5:150] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    shutil.rmtree(d); return n,("KILLED %d: %s"%(len(fails),fails[0]) if fails else f"SURVIVED rc {r.returncode} {r.stderr[-200:]}")
with ThreadPoolExecutor(int(sys.argv[1])) as ex:
    for n,v in ex.map(one,M): print(n,"|",v,flush=True)
