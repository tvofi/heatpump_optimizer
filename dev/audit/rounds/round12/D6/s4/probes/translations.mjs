// D6-s4 probe: card strings whose translation names another thing than the English and than the language's own options page.
// Metric: count of (language, key) pairs where L(key) in that language matches the wrong-term pattern while the product's
//   own name for the thing in translations/<lang>.json does not. Key of the count: the string L() returns.
// Command (export root): PYTHONPATH=tests/hastub node dev/audit/rounds/round12/D6/s4/probes/translations.mjs
// Expected: RESULT mistranslated=34 count, exact; control_misnamed=0. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import fs from "node:fs";
import vm from "node:vm";
const C = "custom_components/heatpump_optimizer/";
const src = fs.readFileSync(C + "www/heatpump-optimizer-card.js", "utf8");
// The production table and the production lookup, evaluated as shipped.
const from = src.indexOf("const STRINGS = {");
const to = src.indexOf("\n}\n", src.indexOf("function L(key, vars)")) + 3;
const api = vm.runInNewContext(src.slice(from, to) + "\n({ L, setLanguage })", {});
const tr = Object.fromEntries(["sv", "de", "fi", "nb", "da"].map((l) =>
  [l, JSON.parse(fs.readFileSync(`${C}translations/${l}.json`, "utf8"))]));
const at = (l, p) => p.split("|").reduce((o, k) => o && o[k], tr[l]);
const second = "entity|sensor|hybrid_source|name";
const heatMeter = "options|step|entities_metering|sections|meters|data|heat_pump_heat_energy_entity";
const rows = [];
const add = (langs, keys, wrong, ref, what) => {
  for (const l of langs) for (const k of keys) rows.push([l, k, wrong, ref, what]);
};
add(["sv", "de", "fi", "nb", "da"], ["series.heat_source", "series.heat_source_note", "editor.heat_source_help"],
  /e(x|ks)tern|ulkoi/i, second, "second heat source called the external one (the detected wood or stove heat's name)");
add(["fi"], ["health.cop_reason_heat_metered", "health.cop_reason_estimated_inputs", "health.cop_reason_no_heat_reading",
  "health.cop_reason_sensor_estimate", "health.cop_reason_unaligned_meters", "health.cop_reason_counter_reset",
  "health.cop_reason_counter_rollover", "health.cop_reason_counter_resolution", "score.part_machine"],
  /lämpömittari|lämpö- ja tehomittar/i, heatMeter, "heat meter called a thermometer");
add(["sv", "de", "fi"], ["boost.cooling_continues"], /tilloppsbrytare|Vorlaufschalter|menokytkin/i, null, "power switch called a flow-water switch");
add(["sv", "fi", "nb"], ["reasons.room_floor"], /golvet|lattiaa|gulvet/i, null, "lower temperature limit called the physical floor");
add(["fi"], ["errors.diag_wrong_entity", "errors.diag_wrong_entity_fallback"], /asetettu arvoon/i, null, "option name called a value");
add(["da"], ["advisor.restore_detail"], /før driften/i, null, "model drift called operation");
add(["de"], ["plan.shared_band_title"], /Deine gemeinsame/, null, "their combined power called yours");
let bad = 0, control = 0;
for (const [l, k, wrong, ref, what] of rows) {
  api.setLanguage(l);
  const text = api.L(k), name = ref ? at(l, ref) : null;
  if (ref && typeof name !== "string") throw new Error(`no ${ref} in ${l}`);
  const hit = wrong.test(text) && !(name && wrong.test(name));
  if (hit) bad += 1;
  console.log(`PROBE ${l}:${k} arm=false misleads=${hit ? 1 : 0} ${what}: ${text.slice(0, 70)}${name ? ` | product name: ${name}` : ""}`);
}
// Null control: the savings notes name the same second source, and must not hit.
for (const l of ["sv", "de", "fi", "nb", "da"]) {
  api.setLanguage(l);
  if (/e(x|ks)tern|ulkoi/i.test(api.L("savings.hybrid_note"))) control += 1;
}
console.log(`RESULT mistranslated=${bad} count`);
console.log(`RESULT control_misnamed=${control} count`);
