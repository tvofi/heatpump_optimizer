// What the chart's tooltip and hover text say of 1, 2, 3, 8 and 32 zones, in the three languages (p3's states).
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
for (const [k, z] of Object.entries(JSON.parse(fs.readFileSync(REAL, "utf8")))) for (const language of ["en", "sv", "de"]) {
  const { ctx } = rig.makeCardContext(); const Card = rig.loadCard(ctx, src);
  const card = rig.buildCard(Card, z.states, {}, { language, user: { is_admin: true }, callService: async () => ({}) });
  card._onCardClick({}); card.dialog.page = "plan"; card._render();
  const built = card._buildSeries(); const list = Array.isArray(built) ? built : built.series || Object.values(built).find(Array.isArray);
  const house = list.find((s) => (s.lines || []).some((l) => l.name)) || list.find((s) => s.field === "room");
  const names = house ? [...new Set(house.lines.map((l) => l.name || l.labelKey))] : [];
  const tip = ctx.tooltipRows || (ctx.globalThis || {}).tooltipRows; let rows = [];
  try { const t = house.lines[0].points[4].t; rows = tip([house], t, { seriesUnit: () => "°C", isLowerModelled: () => false, actionMode: "" }); rows = (rows.rows || rows).map((r) => (r.label || r.name || "") + " " + (r.value || r.text || "")); } catch (e) { rows = [`no direct call: ${String(e.message).slice(0, 60)}`]; }
  const title = (rig.collect(card.shadowRoot).join("\n").match(/title="([^"]*(?:also drawn|även|ebenfalls|auch)[^"]*)"/) || [])[1] || "";
  console.log(`${k} ${language}: ${names.length} names ${names.slice(0, 3).join(" / ")} | tooltip ${rows.length}: ${rows.slice(-2).join(" / ")} | hover ${title.length} characters: ${title.slice(0, 120)}`);
}
