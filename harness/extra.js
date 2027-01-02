  // reviewer's probes
  const CH = 0.05, RUN = 0.1, vals = [null, undefined, "", "0.07", NaN, 0, 0.01, 0.03, 0.04, 0.05, 0.0500001, 0.06, 0.07, 0.09, 0.1, 0.1000001, 0.2, 0.4, 1, 2.5];
  const n = (v) => Number(v) || 0;
  let bad = [];
  for (const a of vals) for (const b of vals) {
    const row = { space_power: a, dhw_power: b };
    const on = n(a) + n(b) > RUN;
    for (const [f, v] of [["space_power", a], ["dhw_power", b]]) if (fn("channelHeats")(row, f) !== (on && n(v) > CH)) bad.push([a, b, f]);
  }
  check("P1 grid against the rule of thermal_model", !bad.length, JSON.stringify(bad));
  const mk = (sp, dh, opt = {}) => {
    const st = structuredClone(slotStates), T = plan.space_plan.forecast.slice(0, 6).map((p) => p.t);
    if (sp) st[DEFAULT_SPACE].attributes.forecast = sp.map((v, i) => ({ t: T[i], price: 1, ...(v === undefined ? {} : { space_power: v }) })); 
    else delete st[DEFAULT_SPACE];
    if (dh) st[DEFAULT_DHW].attributes.forecast = dh.map((v, i) => ({ t: (opt.z ? new Date(Date.parse(T[i + (opt.off || 0)])).toISOString() : T[i + (opt.off || 0)]), price: 1, ...(v === undefined ? {} : { dhw_power: v }) }));
    else delete st[DEFAULT_DHW];
    if (opt.unavail) st[opt.unavail].state = "unavailable";
    if (opt.str) for (const k of [DEFAULT_SPACE, DEFAULT_DHW]) st[k].attributes.forecast = JSON.stringify(st[k].attributes.forecast);
    const c = build(st, { what_if: true }), f0 = Date.parse(T[0]), d = c.manual.draft();
    let cost; try { cost = c.manual.costDelta().planned.toFixed(4); } catch (e) { cost = "THROW " + e.message; }
    return ["space", "dhw"].map((ch) => (d[ch] || []).map((r) => `${(r.start - f0) / 9e5}-${(r.end - f0) / 9e5}`).join()).join("|") + " cost " + cost;
  };
  const show = (name, got) => console.log("PROBE", name, "=>", got);
  show("heat only, no dhw sensor", mk([0.07, 0.4, 0.1, 0.11, 0, 0], null));
  show("hot water only, no space sensor", mk(null, [0.07, 0.4, 0.1, 0.11, 0, 0]));
  show("hot water only, space all null", mk([null, null, null, null, null, null], [0.07, 0.4, 0.1, 0.11, 0, 0]));
  show("modulating floor 0.4, shared 0.33/0.07", mk([0.33, 0.33, 0.4, 0, 0, 0], [0.07, 0.05, 0, 0.4, 0, 0]));
  show("missing key", mk([undefined, 0.07, 1, 0, 0, 0], [1, 1, undefined, 0, 0, 0]));
  show("iso Z grid", mk([0.07, 0.07, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], { z: 1 }));
  show("string forecast", mk([0.07, 0.07, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], { str: 1 }));
  show("dhw plan starts a step later", mk([0.07, 0.07, 0.07, 0, 0, 0], [1, 1, 0, 0, 0], { off: 1 }));
  show("dhw unavailable", mk([0.07, 1, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], { unavail: DEFAULT_DHW }));
  const before = JSON.stringify(two._hass.states[DEFAULT_SPACE].attributes.forecast); two.plan.stepsOf("space");
  check("P2 the payload is not written to", before === JSON.stringify(two._hass.states[DEFAULT_SPACE].attributes.forecast));
  // the hatched band over a shared step
  const band = (sp, dh) => { const c = build((() => { const st = structuredClone(both); st[DEFAULT_SPACE].attributes.forecast.forEach((p) => { p.space_power = sp; }); st[DEFAULT_DHW].attributes.forecast.forEach((p) => { p.dhw_power = dh; }); return st; })()); return /patternUnits="userSpaceOnUse" patternTransform="rotate\(45\)"/.test(collect(c.shadowRoot).join("")); };
  show("band 0.07/0.07, 0.07/0.05, 0.06/1, 0.05/1", [band(0.07, 0.07), band(0.07, 0.05), band(0.06, 1), band(0.05, 1)].join());
