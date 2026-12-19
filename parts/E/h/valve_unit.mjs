// D6 harness: the advisor's "Valve target {to} °C" row vs the recommendation it reads.
// Run from the worktree root: node <this>
// Instrumented symbol: the card's advisorRows (valve builder via advisorRow), driven
// in tests/card_rig.mjs's context. Input: the valve recommendation sensor as Home
// Assistant serves it -- it is a device_class temperature sensor (sensor.py
// ValveTargetRecommendationSensor), so HA converts its state to the viewer's unit
// system. Count key: rows whose rendered "{n} °C" figure differs (>0.25) from the
// recommendation in °C the backend computed.
import fs from "fs";
import path from "path";
import { pathToFileURL } from "url";
const { makeCardContext, loadCard } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const { ctx } = makeCardContext();
loadCard(ctx, src);
const advisorRows = (await import("vm")).default.runInContext("advisorRows", ctx);
const served = (c, imperial) => imperial
  ? { state: String(Math.round((c * 9 / 5 + 32) * 10) / 10), unit: "°F" }
  : { state: String(c), unit: "°C" };
const run = (imperial) => {
  let bad = 0;
  for (const rec of [18, 20, 22, 24]) {
    const s = served(rec, imperial);
    const st = { state: s.state, attributes: { unit_of_measurement: s.unit, device_class: "temperature",
      configured_target: 0, mixing_valve_mode: "manual", reason: "" } };
    const plan = { statEntity: (sfx) => (sfx === "_valve_target_recommendation" ? st : null), currency: () => "SEK" };
    const rows = advisorRows({ plan, hass: {} });
    const row = rows.find((r) => r.kind === "valve");
    const m = row && /([\d.]+)\s*°C/.exec(row.title);
    const shown = m ? Number(m[1]) : NaN;
    console.log(`${imperial ? "imperial" : "metric  "} rec=${rec}°C served=${s.state}${s.unit} title=${JSON.stringify(row && row.title)} apply_target=${row && row.target}`);
    if (!(Math.abs(shown - rec) <= 0.25)) bad++;
  }
  return bad;
};
const imp = run(true), met = run(false);
console.log(`RESULT valve_celsius_mislabels_imperial=${imp} null_metric=${met}`);
