// F3 and F4 closed or not: 1, 2, 3, 8, 17, 20 and 32 zones. Tidy, save, redraw outside the editor: every box at its own place and none moved by the redraw; and the verdict's words.
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
const all = JSON.parse(fs.readFileSync(REAL, "utf8"));
const P = "sensor.heat_pump_optimizer_plan_space_heating";
for (const [k, z] of Object.entries(all)) {
  for (const language of ["en", "sv", "de"]) {
    const { ctx } = rig.makeCardContext(); const Card = rig.loadCard(ctx, src); const sent = [];
    const states = JSON.parse(JSON.stringify(z.states)); const id = Object.keys(states).find((e) => states[e].attributes.setup_topology);
    const at = states[id].attributes;
    const card = rig.buildCard(Card, states, {}, { language, user: { is_admin: true }, callService: async (...a) => { sent.push(a); return {}; } });
    card._onCardClick({}); card.dialog.page = "setup"; card._render();
    const ed = card.layoutEditor; ed.toggle(at.setup_topology); card._render();
    const drawn = ed.boxes.map((b) => [b.place, b.x, b.y, b.h]); const bottom = Math.max(...drawn.map((b) => b[2] + b[3]));
    ed.tidy(); card._render();
    const spot = (bs) => new Set(bs.map((b) => `${b.x},${b.y}`)).size; const after = ed.boxes.map((b) => ({ ...b }));
    const pos = ed.edit.positions; const moved = after.filter((b) => pos[b.place] && (pos[b.place][0] !== b.x || pos[b.place][1] !== b.y)).map((b) => b.place);
    const overlap = after.filter((a) => after.some((b) => b !== a && b.x === a.x && b.y < a.y + a.h && a.y < b.y + b.h)).length;
    // as stored and drawn again, the editor closed
    at.setup_topology.positions = JSON.parse(JSON.stringify(pos)); ed.edit = null; card._render();
    const html = rig.collect(card.shadowRoot).join("\n");
    // the verdict when a zone's pipe is cut
    const ed2 = card.layoutEditor; ed2.toggle(at.setup_topology); card._render(); let words = "";
    const zones = Object.keys(at.setup_topology.zone_emitters || {}); const cut = ed2.edit.edges.find((e) => zones.includes(e[1]));
    if (cut) { ed2.edit.edges = ed2.edit.edges.filter((e) => e !== cut); ed2.evaluate(); words = ed2.edit.verdict || ""; }
    console.log(`${k} ${language}: bottom ${bottom}, ${after.length} boxes on ${spot(after)} places after Tidy, lowest ${Math.max(...Object.values(pos).map((p) => p[1]))}, moved by the drawing ${moved.length}, overlapping ${overlap}; ids in the verdict ${(words.match(/zone_[a-z0-9_-]+/g) || []).length} | ${language === "en" && Number.parseInt(k) < 9 ? words.slice(0, 190) : ""}`);
  }
}
