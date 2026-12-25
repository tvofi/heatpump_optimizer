// the new check's own lines, with STRINGS read from the card file of each commit
import { execFileSync as x } from "node:child_process";
const show = (h, f) => x("git", ["show", `${h}:custom_components/heatpump_optimizer/${f}`], { encoding: "utf8", maxBuffer: 1e8 });
for (const h of ["79ddea0d1ea25951cb6ca6ca799dd565880310de", "9a1f74428cbc8a21d7f2953cc1b7abbb9cd88af1"]) {
  const card = [...show(h, "www/heatpump-optimizer-card.js").matchAll(/"reasons\.later_floor": "([^"]*)"/g)].map((m) => m[1]);
  const langs = ["en", "sv", "de", "fi", "nb", "da"];
  const rows = [["strings.json", card[0]], ...langs.map((l, i) => [`translations/${l}.json`, card[i]])].map(([f, c]) => {
    const s = JSON.parse(show(h, f)).entity.sensor.plan_narrative.state.later_floor;
    return s === c;
  });
  console.log(h.slice(0, 8), card.length, rows.join(" "));
}
