// D12 card CHART / HISTORY / TOOLTIP per plant part (read-only probe, HEAD 004f30d3).
// Metric (one line): per part P and arm, inv[P] = absent-arm plants whose plan chart (series with data,
//   wood lane), any hover tooltip (rows + idle-why), or the history-panned chart names/draws P; thr = plants
//   where build/render/hover/history threw; ren[P] = present-arm plants where P is drawn (null control).
// Count key: the shipped card (tests/card_rig.mjs CARD_PATH) over per-plant entity states published by real
//   coordinator cycles (states.json {plant:{entity_id:{state,attributes}}}); presence from the published
//   setup_topology (dhw, two_zone, wood.present) or the plant's level name (PV, freq, buffer, cooling, rooms).
// Command (repo root, HPO_PLANDATA set):
//   HPO_PLANDATA=$S/p3/plandata node $S/p3/chart_parts.mjs <states.json> [--arm X]
// Arms (perturbations; each must move its count):
//   --arm registry      HA-realistic: entities the registry ships disabled on that plant (our
//                       *_dhw_temperature when it reads unavailable, *_lower_floor_temperature when unavailable)
//                       are absent from hass.states, and a foreign pump sensor sensor.vp_dhw_temperature=48.5
//                       exists (statEntity suffix scan) -> DHW absent-arm invention via the probe overlay
//   --arm poison-zone   single-zone plants publish upper=room+1.5 -> zone invention must rise (detector live)
//   --arm drop-dhw      DHW-present plants lose sensor.*plan_dhw_heating -> DHW ren must fall (null control)
//   --arm registry-noscan  registry + in-memory fix: no suffix scan for _dhw_temperature
//   --arm gate-dhw-hist  in-memory one-line gate on HistorySource.absorb dhw_power (see below)
//   --arm no-wood-whatif wood-present plants publish wood_fuel.show_whatif=false, no slots -> wood ren falls
import fs from "fs";
import vm from "vm";
import path from "path";
const rig = await import(path.resolve("tests/card_rig.mjs"));
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, frozenDateClass, flushHistory } = rig;
const args = process.argv.slice(2);
const plants = JSON.parse(fs.readFileSync(args[0], "utf8"));
const arm = args.includes("--arm") ? args[args.indexOf("--arm") + 1] : "none";
// --only <text>: keep the plants whose name contains <text>, literally (no pattern built from argv).
const only = args.includes("--only") ? args[args.indexOf("--only") + 1] : null;
let src = fs.readFileSync(CARD_PATH, "utf8");
// --arm registry-noscan: registry arm plus the in-memory fix: statEntity never suffix-scans for the tank
// probe (the rule HistorySource.entityIds already states for its probes); foreign_probe_* must fall to 0.
if (arm === "registry-noscan") {
  const from = "const count = this.sensorCount(states);";
  if (!src.includes(from)) throw new Error("noscan anchor");
  src = src.replace(from, 'if (suffix === "_dhw_temperature") return null;\n    ' + from);
}
// --arm gate-dhw-hist: the one-line fix, in memory -- the recorded past draws dhw_power only where the
// install publishes a DHW plan; the DHW absent-arm invention must fall to 0 and the DHW present arm hold.
if (arm === "gate-dhw-hist") {
  const from = 'add("dhw_power", powered, (r) => kwIf(r, r.state === "hot_water"));';
  if (!src.includes(from)) throw new Error("gate-dhw-hist: anchor not found");
  src = src.replace(from, 'if ((this.host.plan.forecast(this.host.plan.resolveEntity("dhw")) || []).length) ' + from);
}
const HOUR = 3600000;
const PARTS = ["dhw", "zones", "wood", "pv", "buffer", "freq", "cooling", "rooms"];
const cnt = {}; for (const p of PARTS) cnt[p] = { abs: 0, inv: 0, pres: 0, ren: 0, exInv: [], exMiss: [], why: {} };
let thr = 0, runs = 0, hwOnNoDhw = 0; const fp = { absent: 0, present: 0 }; const thrEx = {};
const RealDate = Date;

function presence(name, st) {
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  const topo = (sp && sp.attributes.setup_topology) || {};
  const lvl = (re) => { const m = re.exec(name); return m ? m[1] === "present" : null; };
  return {
    dhw: topo.dhw === undefined ? null : !!topo.dhw,
    zones: topo.two_zone === undefined ? null : !!topo.two_zone,
    wood: topo.wood ? !!topo.wood.present : null,
    pv: lvl(/CONF_PV_PRODUCTION_ENTITY=(absent|present)/),
    buffer: lvl(/CONF_BUFFER_TANK_TEMP_ENTITY=(absent|present)/),
    freq: lvl(/CONF_COMPRESSOR_FREQ_ENTITY=(absent|present)/),
    cooling: /summer_cool|COOLING|cooling_circuit/i.test(name) ? true : null,
    rooms: lvl(/CONF_ROOM_TEMPERATURE_ENTITIES=(absent|present)/),
  };
}

function historyStub(states, calls) {
  return async (method, p) => {
    calls.push(p);
    const m = /^history\/period\/([^?]+)\?(.*)$/.exec(String(p));
    if (!m) throw new Error(`unexpected callApi ${p}`);
    const start = RealDate.parse(decodeURIComponent(m[1]));
    const q = new URLSearchParams(m[2]);
    const end = RealDate.parse(q.get("end_time"));
    const ids = (q.get("filter_entity_id") || "").split(",").filter(Boolean);
    const out = [];
    for (const id of ids) {
      const s = states[id]; if (!s) continue;
      const rows = []; let i = 0;
      for (let t = start; t < end; t += 20 * 60000, i++) {
        let state = String(s.state); let attrs = {};
        const n = Number(s.state);
        if (/heat_pump_action$/.test(id)) {
          state = i % 2 ? "off" : String(s.state);
          attrs = { power_kw: i % 2 ? 0 : Number((s.attributes || {}).power_kw) || 2.0 };
        } else if (s.state !== "" && Number.isFinite(n)) state = (n + 0.3 * Math.sin(i / 3)).toFixed(2);
        const stamp = new RealDate(t).toISOString();
        rows.push({ entity_id: id, state, attributes: attrs, last_changed: stamp, last_updated: stamp });
      }
      if (rows.length) out.push(rows);
    }
    return out;
  };
}

function perturb(st, pres) {
  const spId = Object.keys(st).find((k) => st[k] && st[k].attributes && st[k].attributes.plan_kind === "space");
  if (arm === "registry" || arm === "registry-noscan") {
    for (const suf of ["_dhw_temperature", "_lower_floor_temperature"]) {
      const id = `sensor.heat_pump_optimizer${suf}`;
      if (st[id] && !Number.isFinite(Number(st[id].state))) delete st[id];
    }
    st["sensor.vp_dhw_temperature"] = { state: "48.5", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
  }
  if (arm === "poison-zone" && pres.zones === false && spId) {
    for (const q of st[spId].attributes.forecast || []) if (q.room != null) { q.upper = q.room + 1.5; q.lower = q.room - 1.5; }
  }
  if (arm === "drop-dhw" && pres.dhw) {
    for (const k of Object.keys(st)) if (st[k] && st[k].attributes && st[k].attributes.plan_kind === "dhw") delete st[k];
  }
  if (arm === "no-wood-whatif" && pres.wood && spId && st[spId].attributes.wood_fuel) {
    st[spId].attributes.wood_fuel = { ...st[spId].attributes.wood_fuel, show_whatif: false, slots: [] };
  }
}

for (const [plant, states0] of Object.entries(plants).sort()) {
  if (!states0 || (only !== null && !plant.includes(only))) continue;
  const st = JSON.parse(JSON.stringify(states0));
  const pres = presence(plant, st);
  perturb(st, pres);
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  const fc = (sp && sp.attributes.forecast) || [];
  if (!fc.length) continue;
  runs += 1;
  const t0 = RealDate.parse(fc[0].t);
  const { ctx } = makeCardContext();
  ctx.Date = frozenDateClass(RealDate, t0);
  const seen = { live: [], tip: [], hist: [], html: "" };
  const calls = [];
  try {
    const Card = loadCard(ctx, src);
    const L = vm.runInContext("L", ctx);
    const extraFields = vm.runInContext("extraFields", ctx);
    const lineLabel = vm.runInContext("lineLabel", ctx);
    const c = buildCard(Card, st, {}, { callApi: historyStub(st, calls) });
    c.dialog.open(); c.dialog.page = "plan"; c._render();
    const names = (series, tag) => {
      const out = [];
      for (const s of series || []) {
        if (!s.hasData) continue;
        const lines = (s.lines || []);
        if (lines.some((l) => l.primary)) out.push(`${tag}:${s.key}`);
        for (const l of extraFields(s)) out.push(`${tag}:${s.key}/${l.field}=${lineLabel(s, l, () => c.plan.lowerFloorModelled())}`);
      }
      return out;
    };
    seen.live = names(c._series, "live");
    // A live tank point carrying the foreign sensor's 48.5 (registry arm): the probe overlay read a sensor
    // that is not this integration's.
    const dt = (c._series || []).find((x) => x.key === "dhw_temp");
    seen.foreignProbe = !!(dt && (dt.lines || []).some((l) => l.points.some((q) => q.v === 48.5)));
    seen.html = collect(c.shadowRoot).join("");
    const hover = (from, to) => {
      const tips = [];
      const rect = { width: 900, height: 420, left: 0, top: 0 };
      const xs = [];
      const pl = c._plot;
      if (pl) {
        for (const q of fc) { const t = RealDate.parse(q.t); if (t >= pl.windowStart && t <= pl.windowEnd) xs.push(pl.scaleX(t) + 0.01); }
        for (let x = pl.plotL; x <= pl.plotR; x += 9) xs.push(x);
      }
      for (const x of xs) {
        c._onPointerMove({ clientX: x, currentTarget: { getBoundingClientRect: () => rect } });
        const tt = c.shadowRoot.querySelector(".tooltip");
        if (tt && !tt.hidden && tt.innerHTML) tips.push(tt.innerHTML);
      }
      return tips;
    };
    seen.tip = hover();
    // History: pan 12 h into the recorded past, let the fetch land, rebuild, hover the past.
    c.view.panBy(-12 * HOUR); c._render();
    await flushHistory(); c._render();
    seen.hist = names(c._series, "hist").filter((n) => true);
    // Only the measured (left of the first forecast step) points count as history.
    const pastNames = [];
    for (const s of c._series || []) {
      for (const l of s.lines || []) {
        if (l.points.some((p) => p.t < t0)) pastNames.push(`past:${s.key}/${l.field}`);
      }
    }
    seen.hist = seen.hist.concat(pastNames);
    seen.histTip = hover();
    seen.histHtml = collect(c.shadowRoot).join("");
    if (process.env.DUMP_TIP) { const tt = seen.histTip.find((x) => /DHW heating/.test(x)); if (tt) console.log("TIP", plant, tt.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").slice(0, 400)); }
  } catch (e) {
    thr += 1; const k = String(e && e.message || e).slice(0, 100).replace(/[0-9.]+/g, "#");
    (thrEx[k] = thrEx[k] || []).push(plant);
    continue;
  }
  const sigOf = (names, tipText, chartHtml) => ({
    dhw: [
      ...names.filter((n) => /:dhw_(slots|temp)/.test(n)),
      ...(/DHW tank temperature|DHW heating|Hot water, expected error|Hot water off|hot water off|hot-water minimum/.test(tipText) ? ["tooltip"] : []),
    ],
    zones: [
      ...names.filter((n) => /house_temp\/(upper|lower)/.test(n)),
      ...(/Upper floor|Lower floor/.test(tipText) ? ["tooltip"] : []),
    ],
    wood: [
      ...(/data-channel="wood"/.test(chartHtml) ? ["wood-lane"] : []),
      ...(/[Ww]ood/.test(tipText) ? ["tooltip"] : []),
    ],
    pv: [...(/solar surplus/.test(tipText) ? ["tooltip-solar-ahead"] : []), ...(/Using solar surplus/.test(tipText) ? ["tooltip-reason-solar"] : [])],
    buffer: [...(/[Bb]uffer/.test(tipText) ? ["tooltip"] : [])],
    freq: [...(/[Ff]requency|\bHz\b/.test(tipText) ? ["tooltip"] : [])],
    cooling: [...(/[Cc]ool/.test(tipText) ? ["tooltip"] : [])],
    rooms: [...(/House temperature/.test(tipText) ? ["tooltip-house"] : [])],
  });
  const liveSig = sigOf(seen.live, seen.tip.join("\n"), seen.html);
  const histSig = sigOf(seen.hist.filter((n) => n.startsWith("past:")), (seen.histTip || []).join("\n"), "");
  if (seen.foreignProbe) (pres.dhw ? fp.present++ : pres.dhw === false ? fp.absent++ : 0);
  const act = st["sensor.heat_pump_optimizer_heat_pump_action"];
  if (pres.dhw === false && act && act.state === "hot_water") hwOnNoDhw++;
  for (const p of PARTS) {
    const on = pres[p]; if (on === null) continue;
    const hl = liveSig[p].length > 0, hh = histSig[p].length > 0;
    const c = cnt[p];
    if (on === false) {
      c.abs += 1; c.invLive = (c.invLive || 0) + hl; c.invHist = (c.invHist || 0) + hh;
      if (hl || hh) { c.inv += 1; if (c.exInv.length < 2) c.exInv.push(`${plant} <live:${[...new Set(liveSig[p])].join(",")} hist:${[...new Set(histSig[p])].join(",")}>`);
        for (const s of new Set(liveSig[p])) c.why["live " + s] = (c.why["live " + s] || 0) + 1;
        for (const s of new Set(histSig[p])) c.why["hist " + s] = (c.why["hist " + s] || 0) + 1; }
    } else {
      c.pres += 1;
      if (hl) c.ren += 1; else if (c.exMiss.length < 3) c.exMiss.push(plant);
    }
  }
}
for (const [k, ps] of Object.entries(thrEx)) console.log(`THROW ${ps.length} ${k} e.g. ${ps.slice(0, 2).join(" | ")}`);
for (const p of PARTS) {
  const c = cnt[p];
  console.log(`RESULT part=${p} arm=${arm} absent=${c.abs} invented=${c.inv} invented_live=${c.invLive || 0} invented_history=${c.invHist || 0} present=${c.pres} rendered_live=${c.ren}`);
  if (c.inv) console.log(`  INV ${p}: ${JSON.stringify(c.why)} e.g. ${c.exInv.join(" | ")}`);
  if (c.pres && c.ren < c.pres) console.log(`  MISS ${p}: e.g. ${c.exMiss.join(" | ")}`);
}
console.log(`RESULT foreign_probe_dhw_absent=${fp.absent} foreign_probe_dhw_present=${fp.present} arm=${arm}`);
console.log(`RESULT action_hot_water_on_no_dhw=${hwOnNoDhw}`);
console.log(`RESULT runs=${runs} throws=${thr} arm=${arm}`);
