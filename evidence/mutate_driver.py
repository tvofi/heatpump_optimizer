import subprocess, sys, pathlib, json
WT = pathlib.Path(sys.argv[1])
C = "custom_components/heatpump_optimizer/"
M = {
 "M1_humidity_default_reader": (C+"coordinator.py",
   """        reading = entry_reader(
            self.hass, getattr(self, "_ctx", self)._config, now=dt_util.utcnow
        ).read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=entity_id)""",
   """        reading = InputReader(self.hass, {}).read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=entity_id)"""),
 "M2_pv_gate_off": (C+"inputs.py",
   """        if not self.read(key, entity_id=entity_id).ok:
            return None
        return state_power_kw""",
   """        return state_power_kw"""),
 "M3_reply_ended_arm_off": (C+"coordinator.py",
   """    if covering_forecast_row(rows, now) is None:
        return f"Forecast for {entity_id} ends before now"
""", ""),
 "M4_current_weather_row0": (C+"coordinator.py",
   """    row = covering_forecast_row(forecast, now)
    if row is None:
        return 0.0, 0.0""",
   """    row = forecast[0] if forecast else None
    if row is None:
        return 0.0, 0.0"""),
 "M5_quiet_off": (C+"inputs.py",
   """            reading.quiet = reading.key in PUSHED_FLAG_KEYS and not source_polls(
                self.hass, reading.entity_id or "", state
            )
""", ""),
 "M5b_quiet_ignore_polls": (C+"inputs.py",
   """            reading.quiet = reading.key in PUSHED_FLAG_KEYS and not source_polls(
                self.hass, reading.entity_id or "", state
            )""",
   """            reading.quiet = reading.key in PUSHED_FLAG_KEYS"""),
 "M5c_details_quiet_skip_off": (C+"inputs.py",
   """if reading.entity_id is None or reading.ok or reading.quiet:""",
   """if reading.entity_id is None or reading.ok:"""),
 "M6_live_outdoor_not_handed": (C+"coordinator.py",
   """        outdoor = hold_current_hour(
            outdoor, step_starts, health.live(CONF_OUTDOOR_TEMP_ENTITY) if health else None
        )
""", ""),
 "M6b_hold_whole_series": (C+"plan_step.py",
   """starts[i].timestamp() < end else v""", """True else v"""),
 "M7_bool_admitted": (C+"coordinator.py",
   """    elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)""",
   """    elif isinstance(data, (int, float)):"""),
 "M7b_bool_admitted_parse": (C+"coordinator.py",
   """    parsed = [None if isinstance(raw, (bool, type(None))) else float(raw)""",
   """    parsed = [None if raw is None else float(raw)"""),
 "M8_ha_import_restored": (C+"inputs.py",
   """        return datetime.now(UTC)
""", """        from homeassistant.util import dt as dt_util

        return dt_util.utcnow()
"""),
 "M9_wood_reader_defaults": (C+"coordinator.py",
   """        reader = entry_reader(self.hass, ctx._config, now=dt_util.utcnow)
        outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)""",
   """        reader = InputReader(self.hass, ctx._config)
        outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)"""),
 "M10_entry_reader_scale_drop": (C+"inputs.py",
   """        scale=config.staleness_max_age_scale,
        now=now,""", """        now=now,"""),
}
CMD = ["python3","tools/audit/seat/features_block.py","# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---"]
names = sys.argv[2:] or list(M)
for n in names:
    path, old, new = M[n]
    p = WT/path; src = p.read_text()
    cnt = src.count(old)
    if cnt != 1:
        print(f"{n}: APPLY-FAIL count={cnt}"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(CMD, cwd=WT, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith(("FAIL","fail ","FAILED")) or l.startswith("  FAIL")]
        print(f"{n}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'}")
        for l in fails[:6]: print("    ", l[:220])
        if r.returncode and not fails: print("    tail:", out.strip().splitlines()[-3:])
    finally:
        p.write_text(src)
subprocess.run(["git","-C",str(WT),"status","--short"])
