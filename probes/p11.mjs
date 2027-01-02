// Every page of the real card on the states p11.py wrote, in the three languages: no hole in the text, every zone named as typed.
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
let bad = 0, pages = 0;
for (const [k, z] of Object.entries(JSON.parse(fs.readFileSync(REAL, "utf8")))) {
  const at = z.states["sensor.heat_pump_optimizer_plan_space_heating"].attributes;
  for (const language of ["en", "sv", "de"]) {
    const { ctx } = rig.makeCardContext();
    const Card = rig.loadCard(ctx, src);
    const card = rig.buildCard(Card, z.states, {}, { language, user: { is_admin: true }, callService: async () => ({}) });
    card._onCardClick({});
    for (const page of ["plan", "setup", "process", "health"]) {
      card.dialog.page = page; let text = "";
      try { card._render(); text = rig.collect(card.shadowRoot).join("\n"); } catch (err) { console.log(`THROWS ${k} ${language} ${page}: ${err.message.slice(0, 160)}`); bad++; continue; }
      pages++;
      const shown = text.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, "\n");
      const hole = shown.match(/.{0,40}(undefined|NaN|\[object).{0,40}/);
      const raw = at.zones.filter((r) => page !== "plan" && new RegExp(`(^|[^a-z_])${r.group_id}([^a-z_]|$)`, "m").test(shown) && r.group_id.includes("_")).map((r) => r.group_id);
      const named = at.zones.filter((r) => shown.includes(r.label)).length;
      if (hole || raw.length) { bad++; console.log(`LOOK ${k} ${language} ${page}: ${hole ? hole[0].trim() : ""} ${raw}`); }
      if (language === "en") console.log(`   ${k} ${page}: ${named} of ${at.zones.length} zones named`);
    }
  }
}
console.log(`${pages} pages drawn, ${bad} to look at`);
