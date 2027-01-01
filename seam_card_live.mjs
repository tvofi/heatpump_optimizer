// What a person reads on the card, drawn from the states the real Home Assistant held.
//
//   node seam_card_live.mjs draw ROOT DUMP.json OUT.json     the card of ROOT over every phase of a dump
//   node seam_card_live.mjs compare BASE.json HEAD.json      each line of text only one of the two shows
//
// DUMP.json comes from seam_entities_live.py (its phases carry `at`, the clock). ROOT's own card and
// ROOT's own test rig (tests/card_rig.mjs) are used, the clock stands still at the phase's time.
import fs from "fs";
import path from "path";
import { pathToFileURL } from "url";

const [what, one, two, three] = process.argv.slice(2);
const PAGES = ["plan", "setup", "savings", "advisor", "health"];

const lines = (html) => html
  .replace(/<style[\s\S]*?<\/style>/g, " ")
  .replace(/<(script|defs)[\s\S]*?<\/\1>/g, " ")
  .replace(/<option[\s\S]*?<\/option>/g, " ")
  .replace(/<\/?(b|i|em|strong|code|span class="tile-[nu]")[^>]*>/g, "")
  .split(/<[^>]+>/).map((t) => t.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\s+/g, " ").trim())
  .filter(Boolean);

async function draw(root, dumpFile, outFile) {
  const rig = await import(pathToFileURL(path.join(path.resolve(root), "tests/card_rig.mjs")).href);
  const src = fs.readFileSync(path.join(root, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
  const dump = JSON.parse(fs.readFileSync(dumpFile, "utf8"));
  const out = { root: dump.root, house: dump.house, order: [], phases: {} };
  const Real = Date;
  for (const phase of dump.order) {
    const { entities, at } = dump.phases[phase];
    if (!at) continue;
    const ms = at * 1000, iso = new Real(ms).toISOString();
    const world = rig.makeCardContext({ store: {} });
    world.ctx.Date = rig.frozenDateClass(Real, ms);
    world.ctx.console = { log() {}, info() {}, debug() {}, warn: console.warn, error: console.error };
    const Card = rig.loadCard(world.ctx, src);
    const states = {}, shown = {};
    for (const row of Object.values(entities)) {
      if (row.state === undefined || row.state === null) continue;
      states[row.entity_id] = { entity_id: row.entity_id, state: row.state, attributes: row.attributes || {}, last_changed: iso, last_updated: iso };
      shown[row.entity_id] = { entity_id: row.entity_id, device_id: "house", platform: "heatpump_optimizer", translation_key: row.name_key };
    }
    const hass = { language: "en", config: { state: "RUNNING" }, entities: shown, callService: async () => ({}), callWS: async () => ({}), callApi: async () => [] };
    const said = {};
    try {
      const card = rig.buildCard(Card, states, {}, hass);
      const read = () => rig.collect(card.shadowRoot).slice(0, 1).join("\n");
      const html = read();
      const pill = /<span class="status-pill tone-(\w+)" data-status="(\w+)"([^>]*)>([^<]*)</.exec(html);
      said.pill = pill ? [`${pill[2]} (${pill[1]}): ${pill[4]}${(/title="([^"]*)"/.exec(pill[3]) || ["", ""])[1] ? ` | ${/title="([^"]*)"/.exec(pill[3])[1]}` : ""}`] : ["no pill"];
      said.card = lines(html);
      card.dialog.open();
      said.opens_on = [String(card.dialog.page)];
      for (const page of PAGES) {
        card.dialog.page = page;
        card._render();
        const all = read(), cut = all.search(/<dialog/);
        said[page] = cut < 0 ? ["no dialog"] : lines(all.slice(cut));
      }
    } catch (err) {
      said.error = [`${err.name}: ${err.message} ${(err.stack || "").split("\n")[1] || ""}`];
    }
    out.order.push(phase);
    out.phases[phase] = said;
  }
  fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
  const errors = out.order.filter((p) => out.phases[p].error);
  console.log(`${out.house} ${out.root}: ${out.order.length} phases drawn, ${errors.length} with an error ${errors.map((p) => out.phases[p].error[0]).slice(0, 1)}`);
}

function compare(baseFile, headFile) {
  const a = JSON.parse(fs.readFileSync(baseFile, "utf8")), b = JSON.parse(fs.readFileSync(headFile, "utf8"));
  const grouped = new Map();
  for (const phase of a.order) {
    if (!b.phases[phase]) { console.log(`phase ${phase} only at the base`); continue; }
    for (const part of new Set([...Object.keys(a.phases[phase]), ...Object.keys(b.phases[phase])])) {
      const x = [...(a.phases[phase][part] || [])], y = [...(b.phases[phase][part] || [])];
      const rest = [];
      for (const t of y) { const i = x.indexOf(t); if (i >= 0) x.splice(i, 1); else rest.push(t); }
      if (!x.length && !rest.length) continue;
      const key = JSON.stringify([part, x, rest]);
      if (!grouped.has(key)) grouped.set(key, []);
      grouped.get(key).push(phase);
    }
  }
  const cut = (l) => { const t = l.join(" | "); return t.length > 700 ? `${t.slice(0, 700)}...(${t.length})` : t; };
  for (const [key, at] of grouped) {
    const [part, x, y] = JSON.parse(key);
    console.log(`${part} [${at.join(" ")}]\n   - ${cut(x)}\n   + ${cut(y)}`);
  }
  console.log(`${a.house}: ${grouped.size} differences over ${a.order.length} phases, ${a.root} against ${b.root}`);
}

if (what === "draw") await draw(one, two, three);
else compare(one, two);
// The card leaves timers behind; nothing more is read.
process.exit(0);
