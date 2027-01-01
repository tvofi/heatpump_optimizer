// The boxes the real card draws right after a zone change is saved (nzone-publish).
import fs from "fs"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
for (const [k, z] of Object.entries(JSON.parse(fs.readFileSync(REAL, "utf8")))) {
  const { ctx } = rig.makeCardContext();
  const Card = rig.loadCard(ctx, src);
  const card = rig.buildCard(Card, z.states, {}, { language: "en", user: { is_admin: true }, callService: async () => ({}) });
  card._onCardClick({}); card.dialog.page = "setup"; card._render();
  const text = rig.collect(card.shadowRoot).join("\n");
  const boxes = text.split("<g><title>").slice(1).map((g) => [...g.matchAll(/>([^<>]+)</g)].map((m) => m[1].trim()).filter(Boolean)).filter((b) => /Target|model|measured|heats|^[a-z_0-9]+$/.test(b.join(" ")) );
  console.log(`== ${k}`);
  for (const b of boxes) if (!/^(Outside|Heat pump|System water|House)/.test(b[0])) console.log("   box:", b.slice(0, 6).join(" | ").slice(0, 200));
}
