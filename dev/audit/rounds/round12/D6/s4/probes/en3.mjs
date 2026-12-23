// Measures: the card half of en3.py: renders each string through the card's own functions and judges it against the backend facts.
// Run from the export root (en3.py calls it, facts on stdin): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en3.py
// Expected: 18 PROBE lines, 9 arm=false misleads=1 and 9 arm=control misleads=0.
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import fs from "fs";
import path from "path";
import vm from "vm";
import { pathToFileURL } from "url";

const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")));
const env = rig.makeCardContext();
const ctx = env.ctx;
const Card = rig.loadCard(ctx, fs.readFileSync(rig.CARD_PATH, "utf8"));
const F = JSON.parse(fs.readFileSync(0, "utf8"));
const text = (h) => String(h).replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, "&");
const L = (k, v) => ctx.L(k, v);
const say = (key, arm, shown, contradicted, facts) =>
  console.log(`PROBE ${key} arm=${arm} misleads=${shown && contradicted ? 1 : 0} shown=${shown ? 1 : 0} ${facts}`);

const savingsHtml = (row) => {
  const card = new Card();
  card.setConfig({ type: `custom:${rig.CARD_TAG}` });
  card._hass = { states: {
    "sensor.heatpump_optimizer_plan": { state: "ok", attributes: { forecast: [] } },
    "sensor.heatpump_optimizer_monthly_savings": { state: "unknown",
      attributes: { unit_of_measurement: "SEK", savings_months: [row] } },
  } };
  return text(card._savingsPageHtml());
};

const run = {
  "advisor.refit_wait_detail": (d) => {
    const rows = ctx.restartRows({ statEntity: () => ({ state: "1", attributes: d }) });
    const row = rows.find((r) => r.title === L("advisor.refit_wait_title"));
    const shown = !!row && row.detail.includes("A refit needs");
    const r = d.refit;
    return [shown, r.settled_days >= r.required_days, `need=${r.required_days} settled=${r.settled_days} pairs=${r.pairs} "${row && row.detail}"`];
  },
  "advisor.feedback_title": (d) => feedback(d, "advisor.feedback_title"),
  "advisor.feedback_detail": (d) => feedback(d, "advisor.feedback_detail"),
  "setup.assistant_none_usable": (d) => {
    const got = ctx.assistantOutcomeText(d.out);
    const m = d.out.refused.length;
    return [got === L("setup.assistant_none_usable", { m }), m !== d.sent,
      `sent=${d.sent} refused=${m} already_set=${d.out.unchanged.length} "${got}"`];
  },
  "savings.wood_note": (d) => note(d, "savings.wood_note", "saving_wood_cost"),
  "savings.hybrid_note": (d) => note(d, "savings.hybrid_note", "saving_hybrid_cost"),
  "replay.summary_cost": (d) => {
    const html = text(ctx.replayHtml({ attributes: { plan_replay: d.replay } }, "SEK"));
    const m = html.match(/It cost ([\d.]+) SEK against ([\d.]+) SEK promised\./);
    return [!!m, !!m && Math.abs(Number(m[1]) - d.drawn_cost) > 0.5,
      `drawn=${d.drawn_cost} skipped=${d.skipped}/96 reason=${d.reason} "${m && m[0]}"`];
  },
  "replay.no_meter": (d) => {
    const html = text(ctx.replayHtml({ attributes: { plan_replay: d.replay } }, "SEK"));
    return [html.includes(L("replay.no_meter")), d.metered, `power_meter=${d.metered} skipped=${d.skipped}/96 reason=${d.reason}`];
  },
  "series.heat_note": (d) => {
    const def = vm.runInContext('SERIES_DEFS.find((s) => s.key === "heat_space")', ctx);
    const shown = d.price !== null && L(def.noteKey) === L("series.heat_note") && L(def.noteKey).includes("before part-load losses");
    return [shown, Math.abs(d.price - d.before_losses) > 0.001,
      `published=${d.price} price_over_planned_cop=${d.before_losses}`];
  },
};

function feedback(d, key) {
  const html = text(ctx.feedbackRowHtml(d.offered));
  const listed = d.offered.some((g) => g.key === d.added && html.includes(`(${g.key})`));
  const shown = listed && html.includes(L(key, key.endsWith("detail") ? { list: "" } : {}).split(":")[0]);
  return [shown, d.draw_kw === null && !d.heat_measured,
    `added=${d.added} row_cleared=${d.left.length === 0} measured_draw_kw=${d.draw_kw} energy_read=${d.energy_read}`];
}

function note(d, key, costKey) {
  const shown = savingsHtml(d.row).includes(L(key));
  return [shown, d.price !== null,
    `price=${d.price === null ? null : Number(d.price).toFixed(3)} ${costKey}=${d.row[costKey]} savings_sek=${d.row.savings_sek}`];
}

for (const [key, arm] of Object.entries(F)) {
  for (const name of ["false", "control"]) say(key, name, ...run[key](arm[name]));
}
