{
  const out = [];
  const stateWith = (attrs) => { const s = structuredClone(slotStates);
    Object.values(s).forEach((x) => { if (x.attributes) for (const [k, v] of Object.entries(attrs)) if ("day_end_hour" in x.attributes) x.attributes[k] = v; });
    return s; };
  for (const [name, attrs] of [["null", {}], ["stored fraction 0.4, one off row", { silent_mode_power_fraction: 0.4, quiet_off_windows_spec: "01:00-02:00" }], ["stored fraction 0.4, one silent row", { silent_mode_power_fraction: 0.4, quiet_silent_windows_spec: "01:00-02:00" }], ["stored comfort 14", { comfort_temp_day: 14 }], ["stored end 0", { day_end_hour: 0 }]]) {
    const c = build(stateWith(attrs), { what_if: true }); c.dialog.open();
    const calls = [];
    c._hass = mkHass(c._hass.states, () => ({}));
    c._hass.callService = async (d, s, data) => { calls.push([s, data]); return { response: { results: {} } }; };
    await c.whatIf.run();
    await c.whatIf.onSaveSchedule({ stopPropagation: () => {} });
    await c.whatIf.onSaveSchedule({ stopPropagation: () => {} });
    for (const [s, data] of calls) out.push({ name, service: s, data });
  }
  (await import("node:fs")).writeFileSync(process.env.M3OUT, JSON.stringify(out));
  process.exit(0);
}
