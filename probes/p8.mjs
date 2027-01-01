// Tidy on a house of many zones (nzone-publish): where the boxes end up.
import fs from "fs"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
const real = JSON.parse(fs.readFileSync(REAL, "utf8"));
for (const k of ["8", "32"]) {
  const { ctx } = rig.makeCardContext();
  const Card = rig.loadCard(ctx, src);
  const calls = [];
  const card = rig.buildCard(Card, real[k].states, {}, { language: "en", user: { is_admin: true }, callService: async (...a) => { calls.push(a); return {}; } });
  card._onCardClick({}); card.dialog.page = "setup"; card._render();
  const ed = card.layoutEditor; ed.toggle();
  const at = () => ed.boxes.filter((b) => b.place.startsWith("zone_"));
  const piles = () => { const by = new Map(); for (const b of at()) { const key = `${b.x},${b.y}`; by.set(key, (by.get(key) || 0) + 1); } return [...by].filter(([, n]) => n > 1); };
  console.log(`${k} zones, as drawn: in one place`, JSON.stringify(piles()), "drawing ends at", Math.max(...at().map((b) => b.y + b.h)));
  ed.tidy();
  console.log(`   after Tidy: in one place`, JSON.stringify(piles()), "drawing ends at", Math.max(...at().map((b) => b.y + b.h)));
  await ed.save();
  const sent = calls.at(-1)[2].positions;
  console.log("   sent with y past 2000:", Object.values(sent).filter((p) => p[1] > 2000).length);
}
