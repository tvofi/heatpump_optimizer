// drawing_ablate.mjs <tree> <cells.json> <arms.json|auto> [shard/of] : take one item out of the card's process view at a time
// and draw every plant cell again. Run from <tree>; ACORN names the parser module directory.
// A cell is a plant tests/plant_cells.py prints; identical plants are drawn once and counted by their number of cells.
// The measures are tests/card.mjs's own functions (pvCollinear, pvBoxHits, pvTopoBad, pvC1), read out of that file.
// Per arm: changed = cells whose drawing or view text differs from the untouched card; hard = cells with a defect a reader sees (pipe on pipe, pipe through
// a part, slanted pipe, label on a pipe, part on part, pipe missing, not one piece, text cut at an edge, throw); conv = cells breaking a drawing convention
// only (two pipes at one nozzle, five at one tee); cross = crossings summed over the cells.
import fs from "fs"; import vm from "vm"; import path from "path"; import crypto from "crypto"; import { createRequire } from "module"; import { pathToFileURL } from "url";
const [tree, cellsF, armsF, shard = "0/1"] = process.argv.slice(2);
process.chdir(tree);
const acorn = createRequire(import.meta.url)(process.env.ACORN);
const { makeCardContext } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js";
const SRC = fs.readFileSync(CARD, "utf8"), T = fs.readFileSync("tests/card.mjs", "utf8");
const grab = (n) => { const a = T.indexOf(`  const ${n} = (`), b = T.indexOf("\n  };", a); return T.slice(a, b + 5); };
const helpers = new Function(`${["pvCollinear", "pvBoxHits", "pvTopoBad", "pvSample", "pvC1"].map(grab).join("\n")}; return {pvTopoBad, pvC1};`)();
const cells = []; { const seen = new Map(); for (const c of JSON.parse(fs.readFileSync(cellsF))) { const k = JSON.stringify([c.setup_topology.plant, c.setup_topology.edges]);
  if (seen.has(k)) seen.get(k).n++; else { const e = { topo: c.setup_topology, label: c.label, layout: c.setup_topology.layout, n: 1 }; seen.set(k, e); cells.push(e); } } }
if (process.env.VIEW_ONLY) { // the view text asks what each part is, not how the pipes run: plants enough that every part kind, variant and layout is drawn
  const feats = (c) => [c.layout, ...c.topo.plant.parts.flatMap((p) => Object.entries(p).filter(([k, v]) => k !== "volume_l" && typeof v !== "object").map(([k, v]) => `${p.kind}.${k}=${v}`).concat(`${p.kind}.${(p.ports || []).join()}`, `${p.kind}.v${p.volume_l > 0}`))];
  const left = new Set(cells.flatMap(feats)), keep = []; while (left.size) { const best = cells.map((c) => [feats(c).filter((f) => left.has(f)).length, c]).sort((a, b) => b[0] - a[0])[0][1]; keep.push(best); feats(best).forEach((f) => left.delete(f)); }
  cells.splice(0, cells.length, ...keep); }
const HOT = { heat_pump_supply_temp_entity: "40", heat_pump_return_temp_entity: "34", house_supply_temp_entity: "35", house_return_temp_entity: "30", valve_outlet_temp_entity: "33",
  buffer_tank_temp_entity: "45", wood_tank_top_entity: "70", wood_tank_bottom_entity: "50", dhw_temp_entity: "52" };
const RUNS = { none: {}, on: { heat_pump_switch_entity: "on", space_circulation_pump_entity: "on", vvc_pump_entity: "on", external_heat_entity: "on", heat_pump_power_entity: "2", ...HOT },
  cool: { heat_pump_switch_entity: "on", heat_pump_mode_entity: "cooling", heat_pump_supply_temp_entity: "12", heat_pump_return_temp_entity: "17", heat_pump_thermal_power_entity: "-4", heat_pump_power_entity: "1" },
  alarm: { ...HOT, dhw_temp_entity: "120", heat_pump_switch_entity: "on", heat_pump_defrost_entity: "on", heat_pump_fault_entity: "on", heat_pump_backup_heater_entity: "on", heat_pump_capacity_limited_entity: "on",
    heat_pump_dhw_booster_entity: "on", dhw_disinfection_switch_entity: "on", heat_pump_thermal_power_entity: "123", heat_pump_cop_entity: "3.1", compressor_freq_sensor: "62", heat_pump_duty_entity: "dhw" },
  silent: { heat_pump_switch_entity: "unavailable", heat_pump_cop_entity: "unknown", heat_pump_power_entity: "2", heat_pump_supply_temp_entity: "104", heat_pump_return_temp_entity: "93", house_return_temp_entity: "unknown", buffer_tank_temp_entity: "unavailable", heat_pump_duty_entity: "heating" },
  off: { heat_pump_switch_entity: "off", space_circulation_pump_entity: "off", external_heat_entity: "off", heat_pump_duty_entity: "idle", house_flow_meter_entity: "unavailable", flow_meter_entity: "12", heat_pump_power_entity: "0.1", heat_pump_thermal_power_entity: "0" } };
const states = (topo, vals) => { const st = {}, slots = topo.slots.map((s) => ({ ...s, entity: s.key in vals ? `sensor.pv_${s.key}` : null }));
  for (const key of Object.keys(vals)) if (!slots.some((x) => x.key === key)) slots.push({ key, label: key, place: "heat_pump", entity: `sensor.pv_${key}` }); // published once assigned (setup_slots.slot_driven)
  for (const [k, v] of Object.entries(vals)) st[`sensor.pv_${k}`] = { state: v, attributes: /temp|top|bottom/.test(k) ? { unit_of_measurement: vals === RUNS.silent ? "°F" : "°C" } : /flow/.test(k) ? { unit_of_measurement: "L/min" } : {} };
  return [{ ...topo, slots }, st]; };
const memo = new Map();
// functions the view text reads only through the network and the geometry: for an arm in one of them, those two say whether anything changed
const GEOM = /^process(InsertManifolds|TagRouting|Couple|Geometry|Network|Place)$/;
export function draw(src, geomOnly = false) {
  const rig = makeCardContext(), ctx = rig.ctx || rig.context; vm.runInContext(src, ctx); const f = (n) => vm.runInContext(n, ctx);
  const [net, geom, view] = ["processNetwork", "processGeometry", "processViewHtml"].map(f); const out = [];
  const body = (c) => geomOnly ? "" : crypto.createHash("sha1").update(Object.values(RUNS).map((x) => { const [t, st] = states(c.topo, x); return view(t, st, { dhwActive: x === RUNS.on, darkMode: x === RUNS.cool }); }).join("\n")).digest("hex");
  for (const lang of process.env.VIEW_ONLY ? ["en"] : ["en", "de"]) { vm.runInContext(`setLanguage("${lang}")`, ctx);
  for (const [i, c] of cells.entries()) { const r = lang === "en" ? (out[i] = { h: "", hard: [], conv: [], cross: 0 }) : out[i];
    try { const n = net(c.topo.plant), g = geom(c.topo.plant, n);
      // an unchanged geometry keeps its verdicts: only a moved one is measured again
      const gh = lang + i + crypto.createHash("sha1").update(JSON.stringify([g.paths, g.boxes, g.labels, g.ends, g.width, n.segments, n.junctions])).digest("hex");
      if (memo.has(gh)) { const m = memo.get(gh); r.hard.push(...m.hard); r.conv.push(...m.conv); if (lang === "en") r.cross = m.cross; r.h += gh; if (lang === "en") r.h += body(c); continue; }
      const m = { hard: [], conv: [], cross: g.crossings.length }; memo.set(gh, m);
      const bad = [...helpers.pvTopoBad(c.topo.plant, n, g), ...helpers.pvC1(c.topo, n, g)];
      const right = Math.max(...g.labels.map((l) => l.x + l.w), g.ends.taps ? g.ends.taps.x + 8 + f("L")("process.to_taps").length * 6 : 0); if (right > g.width) bad.push("cut right");
      const left = Math.min(...g.labels.map((l) => l.x)); if (left < 0) bad.push("cut left");
      const v = g.boxes.mixing_valve; if (v && v.x + v.w / 2 - 8 - Math.max(...Object.entries(f("STRINGS")[lang]).filter(([k]) => k.startsWith("process.valve_mode.")).map(([, s]) => s.length)) * 6 < 0) bad.push("cut mode");
      if (Object.values(g.paths).flat(2).some((x) => !Number.isFinite(x))) bad.push("not a number");
      for (const b of bad) (/^(fanInOut|jdeg|deg )/.test(b) ? m.conv : m.hard).push(b);
      r.hard.push(...m.hard); r.conv.push(...m.conv); if (lang === "en") r.cross = m.cross; r.h += gh; if (lang === "en") r.h += body(c);
    } catch (e) { r.hard.push(`throw ${e.message}`.slice(0, 80)); r.h += "throw"; } } }
  return out; }
export function arms() { // auto: every condition, every ordered table row and every hint of the process view's own functions, one at a time; LINES_OF=<census.tsv> keeps the lines the census lists
  const ast = acorn.parse(SRC, { ecmaVersion: "latest", sourceType: "module", locations: true }), A = []; const t = (n) => SRC.slice(n.start, n.end);
  const add = (kind, n, fnn, to, note) => A.push({ kind, line: n.loc.start.line, fn: fnn, start: n.start, end: n.end, to, text: (note || t(n)).replace(/\s+/g, " ").slice(0, 200) });
  (function w(n, fnn) { if (!n || typeof n !== "object") return; if (Array.isArray(n)) return n.forEach((c) => w(c, fnn)); if (!n.type) return;
    if (n.type === "FunctionDeclaration") fnn = fnn || n.id.name;
    if (fnn && /^process[A-Z]/.test(fnn) && fnn !== "processSwitchHtml") {
      if (n.type === "IfStatement" || n.type === "ConditionalExpression") { add("cond=true", n.test, fnn, `(${t(n.test)}, true)`); add("cond=false", n.test, fnn, `(${t(n.test)}, false)`); }
      if (n.type === "LogicalExpression") { add(`left of ${n.operator}`, n, fnn, `(${t(n.left)})`); add(`right of ${n.operator}`, n, fnn, `(${t(n.right)})`); }
      if (n.type === "VariableDeclarator" && ["rules", "jTable", "named"].includes(n.id.name)) for (const e of n.init.elements || []) add("row out", e, fnn, `["", "", "", {}]`);
      if (n.type === "Property" && fnn === "processTagRouting" && /^(fixedTrack|altFixedTrack|packOrder|riserOrder|lane2|stubLeft)$/.test(n.key.name)) add("hint out", n, fnn, `${n.key.name}: undefined`, `${n.key.name}: ${t(n.value)}`);
    }
    for (const k in n) if (!["loc", "start", "end", "type"].includes(k)) w(n[k], fnn); })(ast, null);
  return A; }
const full = draw(SRC), flat = draw(SRC, true); let base = full; const N = cells.reduce((s, c) => s + c.n, 0);
const score = (o) => { const w = (p) => cells.reduce((s, c, i) => s + (p(o[i], i) ? c.n : 0), 0); const kinds = {};
  o.forEach((r, i) => { for (const b of new Set(r.hard.concat(r.conv).map((x) => x.split(/[ =]/)[0]))) kinds[b] = (kinds[b] || 0) + cells[i].n; });
  return { changed: w((r, i) => r.h !== base[i].h), hard: w((r) => r.hard.length), conv: w((r) => r.conv.length), cross: cells.reduce((s, c, i) => s + o[i].cross * c.n, 0),
    layouts: [...new Set(cells.filter((c, i) => o[i].h !== base[i].h).map((c) => c.layout))].join("+"), kinds: Object.entries(kinds).map(([k, v]) => `${k}:${v}`).join(" ") }; };
const [k, of] = shard.split("/").map(Number); const LINES = process.env.LINES_OF ? new Set(fs.readFileSync(process.env.LINES_OF, "utf8").split("\n").filter((l) => l.startsWith("J")).map((l) => +l.split("\t")[4])) : null;
const list = armsF === "auto" ? arms().filter((a) => !LINES || LINES.has(a.line) || /out$/.test(a.kind)).filter((a) => !process.env.VIEW_ONLY || !GEOM.test(a.fn)) : JSON.parse(fs.readFileSync(armsF));
const line = (name, s) => console.log([name, s.changed, s.hard, s.conv, s.cross, s.layouts, s.kinds].join("\t"));
if (k === 0) { console.log(`#cells ${N} plants ${cells.length} arms ${list.length}`); line("UNTOUCHED\t\t\t", score(base)); line("NULL same source again\t\t\t", score(draw(SRC))); }
list.forEach((a, i) => { if (i % of !== k) return; let s; const src = a.edits ? a.edits.reduce((x, [p, q]) => { if (x.split(p).length !== 2) throw new Error(`${a.kind}: not once: ${p.slice(0, 60)}`); return x.replace(p, () => q); }, SRC) : SRC.slice(0, a.start) + a.to + SRC.slice(a.end);
  const g = GEOM.test(a.fn || ""); base = g ? flat : full; try { s = score(draw(src, g)); } catch (e) { s = { changed: N, hard: N, conv: 0, cross: 0, layouts: "all", kinds: `throw ${e.message}`.slice(0, 80) }; } line([a.kind, a.line || "", a.fn || "", a.text || ""].join("\t"), s); });
