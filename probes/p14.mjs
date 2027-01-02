// The card's pages on every sensor of the integration (p14.py): what the health and process pages say of the zones.
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL, LANGS] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
const words = (html) => html.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, "\n").split("\n").map((s) => s.trim()).filter(Boolean);
for (const [k, z] of Object.entries(JSON.parse(fs.readFileSync(REAL, "utf8")))) {
  for (const language of (LANGS || "en").split(",")) {
    const { ctx } = rig.makeCardContext();
    const Card = rig.loadCard(ctx, src);
    const card = rig.buildCard(Card, z.states, {}, { language, user: { is_admin: true }, callService: async () => ({}) });
    card._onCardClick({});
    for (const page of ["health", "process", "setup", "plan"]) {
      card.dialog.page = page; card._render();
      const html = rig.collect(card.shadowRoot).join("\n"); const all = words(html);
      const hole = all.filter((s) => /undefined|NaN|\[object/.test(s));
      let part = [];
      if (page === "health") { const m = html.match(/<div class="health-model">[\s\S]*$/); part = m ? words(m[0]).slice(0, 46) : ["no model part"]; }
      if (page === "process") part = all.filter((s) => /floor|Bedroom|Cellar|Hall|Bath|Office|Garage|Attic|zone_|Guest|Upper|Lower|°C/.test(s)).slice(0, 24);
      if (page === "plan") part = [...html.matchAll(/title="([^"]{3,220})"/g)].map((m) => m[1]).filter((s) => /Ground|Bedroom|Cellar|Lower|Upper/.test(s)).slice(0, 3);
      if (page === "setup") part = all.filter((s) => /Ground|Bedroom|Cellar|Upper floor|Lower floor/.test(s)).slice(0, 10);
      console.log(`${k} ${language} ${page}: ${hole.length ? "HOLE " + hole.slice(0, 3).join(" / ") + " | " : ""}${part.join(" | ")}`);
    }
  }
}
