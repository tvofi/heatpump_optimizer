// zones_card.mjs <tree> <topo.json>: render the dashboard card per case with what production publishes.
import fs from "fs";
import os from "os";
import path from "path";
import vm from "vm";
import { execFileSync } from "child_process";
import { pathToFileURL } from "url";

const tree = path.resolve(process.argv[2]);
const topo = JSON.parse(fs.readFileSync(path.resolve(process.argv[3]), "utf8"));
const rig = await import(pathToFileURL(path.join(tree, "tests/card_rig.mjs")).href);
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "zones-"));
const planFor = (two) => {
  const file = path.join(scratch, `plan${two}.json`);
  let out = "";
  try {
    execFileSync("python3", ["tests/plan_view.py"], { cwd: tree, encoding: "utf8", env: { ...process.env, HPO_PLANDATA: file,
      HPO_PLAN_TWO_ZONE: String(two), PYTHONDONTWRITEBYTECODE: "1", PYTHONPATH: path.join(tree, "tests/hastub") } });
  } catch (e) { out = e.stdout; }  // it writes the payload before exiting 1 on its own checks
  if (out) console.log(`plan_view two_zone=${two} exit 1:`, out.slice(out.indexOf("PLAN VIEW ISSUES")));
  return JSON.parse(fs.readFileSync(file, "utf8"));
};
const plans = [planFor(0), planFor(1)];
fs.rmSync(scratch, { recursive: true });
const errors = [];
const env = rig.makeCardContext();
const { ctx } = env;
ctx.console = { ...console, error: (...a) => errors.push(a.join(" ")), warn: (...a) => errors.push("warn " + a.join(" ")) };
const Card = rig.loadCard(ctx, fs.readFileSync(path.join(tree, rig.CARD_PATH), "utf8"));
const fn = (n) => vm.runInContext(n, ctx);
ctx.Date = rig.frozenDateClass(Date, Date.parse(plans[0].space_plan.forecast[4].t));
const temp = (v) => ({ state: String(v), attributes: { unit_of_measurement: "°C", device_class: "temperature" } });

function statesFor(z, two, rows) {
  const states = rig.withActuals(rig.planStates(plans[two]));
  Object.assign(states[rig.DEFAULT_SPACE].attributes, { setup_topology: z.setup_topology },
    rows ? { zones: z.rows.zones, zone_forecast: Object.fromEntries(z.rows.zones.map((r) => [r.group_id,
      plans[two].space_plan.forecast.map((_, i) => Math.round((r.temperature - 0.01 * i) * 100) / 100)])) } : {});
  states["sensor.heat_pump_optimizer_learning_model_status"] = { state: "learning", attributes: {
    heat_loss_w_per_k: 180, heat_loss: { observable: true, samples: 3 },
    learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3 }, ...z.learner_progress } } };
  Object.assign(states, { "sensor.indoor": temp(20.7), "sensor.lower": temp(19.4), "sensor.kitchen_temp": temp(22.3),
    "sensor.bedrooms_temp": temp(18.6), "sensor.garage_temp": temp(12.8), "sensor.tank": temp(48) });
  return states;
}
function card(states, page, view) {
  const c = rig.buildCard(Card, states);
  if (page) { c._onCardClick({}); c.dialog.page = page; if (view) c.setupView = view; c._render(); }
  return c;
}
const html = (c) => rig.collect(c.shadowRoot).join("\n").replace(/<style[\s\S]*?<\/style>/g, "");
const visible = (h) => [...h.matchAll(/>([^<>]+)</g), ...h.matchAll(/(?:aria-label|title)="([^"]*)"/g)]
  .map((m) => m[1].replace(/\s+/g, " ").trim()).filter(Boolean);
const all = (h, re) => [...h.matchAll(re)].map((m) => m[1]);
const boxes = (h) => h.split("<g><title>").slice(1).map((g) => {
  const body = g.split("</g>\n      <g><title>")[0].split("</svg>")[0];
  return { title: (body.match(/<text class="setup-title"[^>]*>([^<]*)</) || [])[1],
    text: visible(">" + body.slice(body.indexOf("</title>") + 8)).filter((t) => !t.includes("setup-")) };
});

function report(name, z, two, rows) {
  console.log(`\n===== ${name} (plan payload two_zone=${two}, zones/zone_forecast ${rows ? "PRESENT" : "absent"})`);
  errors.length = 0;
  const bad = [], seen = [];
  try {
    const states = statesFor(z, two, rows);
    const note = (where, h) => { for (const t of visible(h)) if (/\b(undefined|NaN|null)\b/.test(t)) bad.push(`${where}: ${t}`); seen.push(h); };

    const main = card(states); note("main", html(main));
    const setup = card(states, "setup", "setup"), sh = html(setup); note("setup", sh);
    console.log("setup box titles:", JSON.stringify(boxes(sh).map((b) => b.title)));
    const zoneBoxes = setup.layoutEditor.boxes.map((b) => b.place).filter((p) => /zone/.test(p));
    console.log("setup zone box places:", JSON.stringify(zoneBoxes));
    for (const b of boxes(sh)) if (/House|floor|slab|radiators|kitchen|bedrooms|garage/i.test(b.title || "")) console.log(`  box ${JSON.stringify(b.title)} text:`, JSON.stringify(b.text));

    const proc = card(states, "setup", "process"), ph = html(proc); note("process", ph);
    const parts = ph.split(/data-part="/).slice(1).map((s) => ({ id: s.slice(0, s.indexOf('"')), text: visible(s.slice(s.indexOf(">"))) }));
    const zp = {};
    for (const p of parts) if (/zone/.test(p.id)) zp[p.id] = [...new Set([...(zp[p.id] || []), ...p.text.slice(0, 4)])];
    console.log("process view zone parts:", JSON.stringify(zp));
    const topoJoined = fn("withZoneGroups")(z.setup_topology, rows ? z.rows.zones : null);
    const zparts = topoJoined.plant.parts.filter((p) => p.kind === "zone");
    console.log("process view zone titles:", JSON.stringify(zparts.map((p, i) => fn("processTitle")(p, i, topoJoined.plant))));
    console.log("process tiles:", JSON.stringify(visible((ph.split('class="tiles pv-kpi"')[1] || "").split("pv-svg")[0])));

    const series = main._buildSeries().series;
    const t = series.find((s) => s.key === "house_temp").lines[0].points[8].t;
    const rowsAt = fn("tooltipRows")(series, t, { seriesUnit: () => "", isLowerModelled: () => main.plan.lowerFloorModelled() }).rows;
    console.log("tooltip rows:", JSON.stringify(rowsAt.map((r) => [r.label, r.value])));
    console.log("temps-panel lines:", JSON.stringify(series.filter((s) => s.panel === "temps").map((s) => [s.key, (s.lines || []).map((l) => `${l.field || s.field}:${l.points.length}`)])));
    main.dialog.open(); const exp = html(main); note("expanded", exp); main.dialog.close();
    console.log("classes naming comfort/target in the expanded chart:", JSON.stringify([...new Set(all(exp, /class="([^"]*(?:comfort|target)[^"]*)"/g))]));
    console.log("main card shows indoor 21.1:", visible(html(main)).some((v) => v.includes("21.1")), "| lines with it:", JSON.stringify([...new Set(visible(html(main) + exp).filter((v) => v.includes("21.1")))].slice(0, 4)));

    const health = html(card(states, "health")); note("health", health);
    console.log("health learner rows (id, title, detail):", JSON.stringify([...health.matchAll(/data-model-row="([^"]*)"[^>]*>(?:<span class="fact-text">)([^<]*)<span class="fact-sub">([^<]*)</g)].filter((m) => /zone|floor|house/.test(m[1])).map((m) => m.slice(1))));

    const everything = visible(seen.join("\n")).join("\n");
    console.log("names visible anywhere:", JSON.stringify(Object.fromEntries(["Kitchen", "Bedrooms", "Garage", "kitchen", "bedrooms", "garage"].map((n) => [n, new RegExp(`\\b${n}\\b`).test(everything)]))));
    console.log("room sensor readings visible (22.3/18.6/12.8):", JSON.stringify(["22.3", "18.6", "12.8"].map((v) => everything.includes(v))));
    console.log("undefined/NaN/null in text or aria/title:", bad.length ? JSON.stringify([...new Set(bad)].slice(0, 8)) : "none");
  } catch (e) {
    console.log("THROWN:", e && e.stack);
  }
  console.log("console errors/warnings:", errors.length ? JSON.stringify(errors.slice(0, 5)) : "none");
}

report("groups3", topo.groups3, 0, false);
report("no groups, two-zone off", topo.nogroups_off, 0, false);
report("no groups, two-zone on", topo.nogroups_on, 1, false);
report("NULL CONTROL groups3 with rows", topo.groups3, 0, true);

console.log("\n===== Tidy (LayoutEditor.tidy, includes redraw), ms over 7 runs");
for (const n of [3, 5, 8]) {
  const z = topo[`groups${n}`];
  const c = card(statesFor(z, 0, false), "setup", "setup");
  c.layoutEditor.toggle(z.setup_topology); c._render();
  const run = (f) => { const ms = []; for (let i = 0; i < 7; i++) { const a = process.hrtime.bigint(); f(); ms.push(Number(process.hrtime.bigint() - a) / 1e6); }
    const s = [...ms].sort((x, y) => x - y); return `first ${ms[0].toFixed(1)} median ${s[3].toFixed(1)} max ${s[6].toFixed(1)}`; };
  const bx = c.layoutEditor.boxes, edges = c.layoutEditor.openEdit().edges;
  const cols = [0, 1, 2].map((k) => bx.filter((b) => b.col === k).length);
  console.log(`groups=${n} boxes=${bx.length} per column=${JSON.stringify(cols)} edges=${edges.length} | tidy: ${run(() => c.layoutEditor.tidy())} | layoutArrange alone: ${run(() => fn("layoutArrange")(bx, edges))}`);
}
