// D4 carry probe: is the plan step that started before `now` (the step in progress) drawn in the default chart window?
// Metric: plants whose live plan chart (series lines with data) carries a point at the first forecast step's time,
// with the clock frozen at that step's start + OFFSET minutes. OFFSET 0 is the null control (the step starts at now).
import fs from "fs"; import vm from "vm"; import path from "path";
const rig = await import(path.resolve("tests/card_rig.mjs"));
const { makeCardContext, loadCard, buildCard, CARD_PATH, frozenDateClass } = rig;
const plants = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const off = Number(process.argv[3] || 0);
const src = fs.readFileSync(CARD_PATH, "utf8");
let runs = 0, drawn = 0;
for (const [plant, st] of Object.entries(plants).sort()) {
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  const fc = (sp && sp.attributes.forecast) || []; if (!fc.length) continue;
  const t0 = Date.parse(fc[0].t);
  const { ctx } = makeCardContext(); ctx.Date = frozenDateClass(Date, t0 + off * 60000);
  const Card = loadCard(ctx, src);
  const c = buildCard(Card, JSON.parse(JSON.stringify(st)), {}, {});
  c.dialog.open(); c.dialog.page = "plan"; c._render();
  runs++;
  const has = (c._series || []).some((s) => s.hasData && (s.lines || []).some((l) => l.points.some((q) => q.t === t0)));
  if (has) drawn++;
}
console.log(`RESULT current_step_drawn=${drawn} of ${runs} plants (offset_min=${off})`);
