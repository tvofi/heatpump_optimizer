// CPU of one drawing of the plan page and of one move of the finger over the chart, by the number of zones (p3's states).
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const [, , REPO, REAL] = process.argv;
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(REPO, rig.CARD_PATH), "utf8");
const cpu = (f, n) => { const a = process.cpuUsage(); for (let i = 0; i < n; i++) f(i); const b = process.cpuUsage(a); return ((b.user + b.system) / 1000 / n).toFixed(2); };
for (const [k, z] of Object.entries(JSON.parse(fs.readFileSync(REAL, "utf8")))) {
  const { ctx } = rig.makeCardContext(); const Card = rig.loadCard(ctx, src);
  const card = rig.buildCard(Card, z.states, {}, { language: "en", user: { is_admin: true }, callService: async () => ({}) });
  card._onCardClick({}); card.dialog.page = "plan"; card._render();
  for (let i = 0; i < 10; i++) card._render();
  const draw = cpu(() => card._render(), 15);
  const list = (() => { const b = card._buildSeries(); return Array.isArray(b) ? b : b.series || Object.values(b).find(Array.isArray); })();
  const tip = ctx.tooltipRows || (ctx.globalThis || {}).tooltipRows; let hover = "-";
  const house = list.find((s) => s.field === "room") || list[0]; const t = house.lines[0].points[4].t;
  try { hover = cpu(() => tip(list, t, { seriesUnit: () => "°C", isLowerModelled: () => false, actionMode: "" }), 400); } catch (e) { hover = String(e.message).slice(0, 50); }
  card.dialog.page = "setup"; card._render(); const setup = cpu(() => card._render(), 15);
  const html = rig.collect(card.shadowRoot).join("").length;
  console.log(`${k} zones: the plan page ${draw} ms, the tooltip ${hover} ms, the setup page ${setup} ms, setup page text ${html} characters`);
}
