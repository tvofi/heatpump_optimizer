// Renders production card functions for the states en2.py passes on stdin (helper of en2.py).
// Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en2.py
// Alone it prints a JSON list of rendered texts, one per request. Expected counts: see en2.py.
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import fs from "fs";
import path from "path";
import { pathToFileURL } from "url";

const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")));
const env = rig.makeCardContext();
env.ctx.console = { log() {}, info() {}, warn() {}, debug() {}, error: console.error };
const src = fs.readFileSync(rig.CARD_PATH, "utf8") +
  "\n;globalThis.__T={healthModelHtml,healthChecklistHtml,healthLearningHtml,advisorInboxHtml,advisorPageHtml};";
const Card = rig.loadCard(env.ctx, src);
const PREFIX = "sensor.heat_pump_optimizer";
const strip = (h) => h.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();

const out = JSON.parse(fs.readFileSync(0, "utf8")).map((req) => {
  const states = rig.planStates({
    space_plan: { forecast: [], slots: [] }, dhw_plan: { forecast: [], slots: [] },
  });
  Object.assign(states[rig.DEFAULT_SPACE].attributes, req.space || {});
  for (const [suffix, st] of Object.entries(req.states || {})) states[PREFIX + suffix] = st;
  const card = rig.buildCard(Card, states, {});
  // health* take the card's PlanSource, advisor* take the card itself.
  const arg = req.fn.startsWith("health") ? card.plan : card;
  return strip(env.ctx.__T[req.fn](arg, true));
});
process.stdout.write(JSON.stringify(out));
