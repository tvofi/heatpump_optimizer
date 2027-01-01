// The real card on the real payloads p3.py wrote (nzone-publish): names, boxes, moving every zone's box, what Save sends.
import fs from "fs";
import vm from "vm";
import path from "path";
import { pathToFileURL } from "url";
const [, , REPO, REAL, OUT, CARD] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(CARD || path.join(REPO, rig.CARD_PATH), "utf8");
const real = JSON.parse(fs.readFileSync(REAL, "utf8"));
const sent = {};
for (const [k, z] of Object.entries(real)) {
  const made = rig.makeCardContext();
  const { ctx } = made;
  const Card = rig.loadCard(ctx, src);
  const fn = (name) => vm.runInContext(name, ctx);
  const calls = [];
  const card = rig.buildCard(Card, z.states, {}, {
    language: "en", user: { is_admin: true }, services: {}, config: {},
    callService: async (...a) => { calls.push(a); return {}; }, callWS: async () => ({}), callApi: async () => [],
  });
  const html = () => rig.collect(card.shadowRoot).join("\n");
  const s = card._buildSeries().series.find((x) => x.key === "house_temp");
  const names = fn("extraFields")(s).map((l) => fn("lineLabel")(s, l, () => false));
  console.log(`\n== ${k} zones: the chart's traces (${names.length}):`, names.slice(0, 4).join(" | "));
  card._onCardClick({}); card.dialog.page = "setup"; card._render();
  const titles = [...html().matchAll(/<text class="setup-title"[^>]*>([^<]*)</g)].map((m) => m[1]);
  const boxes = card.layoutEditor.boxes || [];
  const zone = boxes.filter((b) => b.place.startsWith("zone_"));
  console.log("   box titles:", titles.slice(0, 7).join(" | "));
  console.log(`   zone boxes ${zone.length}, lowest top edge ${Math.max(...zone.map((b) => b.y))}, height ${zone[0] && zone[0].h}; past 2000: ${zone.filter((b) => b.y > 2000).length}`);
  const topo = fn("setupTopology")(card.plan);
  card.layoutEditor.toggle();
  const ed = card.layoutEditor;
  const jumped = [];
  for (const b of zone) {
    const before = (ed.boxes || []).find((x) => x.place === b.place);
    ed.onKeyDown({ key: "ArrowDown", target: { dataset: { place: b.place }, classList: { contains: () => true } }, preventDefault() {}, stopPropagation() {} });
    const after = (ed.boxes || []).find((x) => x.place === b.place);
    if (!after || after.y <= before.y) jumped.push(`${b.place} ${before.y} -> ${after && after.y}`);
  }
  console.log(`   one step down: ${zone.length - jumped.length} moved down, ${jumped.length} did not: ${jumped.slice(0, 3).join("; ")}`);
  console.log("   saveable:", ed.saveable(), "match:", ed.edit && ed.edit.match && ed.edit.match.key);
  await ed.save();
  sent[k] = calls.at(-1) ? calls.at(-1)[2] : null;
  console.log("   Save sends places:", sent[k] && Object.keys(sent[k].positions).slice(0, 4).join(", "));
  // A pipe the layout does not have: what the verdict calls the zone.
  ed.toggle();
  if (!ed.edit) ed.toggle();
  const last = zone.at(-1).place;
  ed.removeEdge(`${topo.edges.find((e) => e[1] === last)?.join(">")}`);
  ed.addEdge("outdoor", last); ed.evaluate();
  console.log("   verdict:", (ed.edit.verdict || "").slice(0, 400));
}
fs.writeFileSync(OUT, JSON.stringify(sent));
