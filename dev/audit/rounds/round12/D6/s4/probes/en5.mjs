// Measures what the card renders for each job en5.py hands it on stdin (the card half of en5.py).
// Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en5.py
// Expected output: none of its own; one JSON document read back by en5.py.
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64, 4 cores.
import fs from "fs";
import vm from "vm";
import path from "path";
import { pathToFileURL } from "url";

const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const jobs = JSON.parse(fs.readFileSync(0, "utf8"));
const r = rig.makeCardContext();
const out = {};
const realLog = console.log;
r.ctx.console = { ...console, log() {}, info() {} };
const Card = rig.loadCard(r.ctx, fs.readFileSync(rig.CARD_PATH, "utf8"));
const run = (s) => vm.runInContext(s, r.ctx);
const text = (html) => String(html).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const ev = (target) => ({ stopPropagation() {}, preventDefault() {}, currentTarget: target, target });

const page = (topo, admin, hass = {}) => {
  const states = { [rig.DEFAULT_SPACE]: { state: "x",
    attributes: { plan_kind: "space", forecast: [], setup_topology: topo } },
    "sensor.a": { state: "20", attributes: {} }, "sensor.b": { state: "21", attributes: {} } };
  const c = rig.buildCard(Card, states, {}, { user: { is_admin: admin }, ...hass });
  c._onCardClick({});
  c.dialog.page = "setup";
  c._render();
  return c;
};
const baseTopo = () => {
  const t = rig.qaTopologies().base;
  t.slots.push({ key: "floor_return_temp_entity", label: "Floor loop return",
    place: "lower_zone", entity: null, domains: ["sensor"] });
  return t;
};

const kinds = {
  summary: (j) => text(run("WhatIfPanel").prototype.summary.call({}, j.result)),
  delta: (j) => {
    const P = run("ManualPlan").prototype;
    return text(P.deltaHtml.call({ costDelta: P.costDelta, laneSpecs: P.laneSpecs, draft: () => ({}),
      host: { plan: { forecastOf: (ch) => (ch === "space" ? j.forecast : []), currency: () => "SEK" } } }));
  },
  svg: (j) => text(run("setupSvgHtml")(j.topo, { slotLive: () => null, unsetOpen: new Set(),
    solarFallback: () => null, setupWidth: () => 0, edit: null }).html),
  hint: (j) => {
    const c = page(baseTopo(), j.admin);
    const html = c._setupPageHtml();
    const hit = [...c.shadowRoot.querySelectorAll(".setup-hit")].find((h) => h.dataset.key);
    const title = hit.getAttribute("aria-label");
    for (const f of hit._listeners.click) f(ev(hit));
    return { hint: text((html.match(/class="setup-hint">[\s\S]*?<\/div>/) || [""])[0].replace(/^class="setup-hint">/, "")),
      title, picker: c.setup.pickerKey !== null };
  },
  fold: (j) => {
    const c = page(baseTopo(), true);
    const fold = () => [...c.shadowRoot.querySelectorAll(".setup-fold-hit")]
      .find((x) => x.dataset.place === "lower_zone");
    const click = () => { const f = fold(); for (const h of f._listeners.click) h(ev(f)); };
    const rows = () => [...c.shadowRoot.querySelectorAll(".setup-hit")]
      .filter((h) => ["lower_floor_temp_entity", "floor_return_temp_entity"].includes(h.dataset.key)).length;
    if (j.deeplink) { c.setup.openPicker("lower_floor_temp_entity", false); c.setup.closePicker(); c._render(); }
    else click();
    const before = { label: fold().getAttribute("aria-label"), rows: rows() };
    click();
    return { before, after: { label: fold().getAttribute("aria-label"), rows: rows() } };
  },
  assign: async (j) => {
    const calls = [];
    const topo = { two_zone: false, dhw: false, valve_mode: "manual", buffer: { volume_l: 500, is_store: true, max_temp: 70 },
      wood: { present: false }, edges: [], slots: [{ key: j.slot, label: "Slot", entity: j.entity,
        place: j.slot === "mixing_valve_target_entity" ? "mixing_valve" : "upper_zone",
        domains: ["sensor"], manual_setpoint: j.setpoint }] };
    const c = page(topo, true, { callService: async (d, s, data) => { calls.push(data); } });
    c.setup.openPicker(j.slot, false);
    c._render();
    const picker = c.shadowRoot.querySelector(".setup-picker");
    const box = picker.querySelector(".sp-setpoint");
    if (box) box.value = String(j.typed);
    if (j.choose !== undefined) c.setup.pickerChoice = j.choose;
    const save = picker.querySelector(".sp-save");
    for (const f of save._listeners.click) await f(ev(save));
    if (!calls.length) for (const f of save._listeners.click) await f(ev(save));
    return { note: c.setup.note, payload: calls[0] };
  },
  verdict: (j) => {
    const c = page(j.topo, true);
    const ed = c.layoutEditor;
    ed.toggle();
    ed.edit.edges = j.edges;
    ed.evaluate();
    return { verdict: ed.edit.verdict, title: text(c._setupPageHtml()).includes("System water") };
  },
};
for (const j of jobs) out[j.id] = await kinds[j.kind](j);
realLog(JSON.stringify(out));
process.exit(0);
