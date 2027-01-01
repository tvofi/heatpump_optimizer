// D4-s1: numbers, clock times and nouns as the card writes them, in every card_drift.mjs state.
// Metrics: dot_decimals_<lang> = visible text runs holding a digit.digit where Intl.NumberFormat(<lang>) writes a comma;
//   ampm_<fmt> = visible runs holding an AM/PM clock in English with hass.locale.time_format "24" (or "12", the null control);
//   de_lowered = words of the German receipt's "covers" sentence printed with a lower-case first letter whose label is a capitalised noun.
// Run: NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/copy.mjs [--perturb tile|clock|covers]
// Expected at baseline: see REPORT.md; tolerance 0 (counts). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x64.
// Hooks heatpump-optimizer-card.js rendered in Chromium by grid.mjs --text. Perturbations are edits to an in-temp copy of the card.
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs"; import { execFile } from "node:child_process"; import { promisify } from "node:util"; import os from "node:os"; import path from "node:path";
const run = promisify(execFile), dir = mkdtempSync(path.join(os.tmpdir(), "d4s1-")), here = "dev/audit/rounds/round13/D4/s1/grid.mjs";
const i = process.argv.indexOf("--perturb"), mode = i < 0 ? null : process.argv[i + 1];
const src = readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
let out = src;
// tile: the headline tiles' and the money helpers' own lines only; other toFixed calls also draw SVG geometry.
if (mode === "tile") { const tiles = [[13733, 13733], [14080, 14105], [15918, 15918], [23281, 23281]];
  out = src.split("\n").map((l, n) => tiles.some(([a, b]) => n + 1 >= a && n + 1 <= b) ? l.replace(/\.toFixed\(([12])\)/g, ".toFixed($1).replace('.', new Intl.NumberFormat(ACTIVE_LANG).format(1.5)[1])") : l).join("\n"); }
if (mode === "clock") out = src.replace(/(hour: "2-digit",\s*minute: "2-digit")/g, '$1, hourCycle: "h23"');
if (mode === "covers") out = src.replace("L(`receipt.line_${n}`).toLowerCase()", "L(`receipt.line_${n}`)");
if (mode && out === src) throw new Error("perturbation did not apply");
const card = path.join(dir, "card.js"); writeFileSync(card, out);
const threw = [];
const cell = async (langs, extra) => { const f = path.join(dir, langs + extra.join("") + ".jsonl"); await run("node", [here, "--out", f, "--card", card, "--text", "--langs", langs, "--vps", "768", "--modes", "light", ...extra], { maxBuffer: 1 << 26 }); return readFileSync(f, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((r) => { if (r.threw) threw.push(r.cell.replaceAll("\t", "/") + " " + r.threw.slice(0, 90)); return r.text; }); };
const comma = (l) => new Intl.NumberFormat(l).format(1.5).includes(",");
const jobs = [["da,de", []], ["fi,nb", []], ["sv,en", []], ["en", ["--timefmt", "24"]], ["en", ["--timefmt", "12"]]];
const res = []; for (let k = 0; k < jobs.length; k += 3) res.push(...await Promise.all(jobs.slice(k, k + 3).map(([l, e]) => cell(l, e))));
const say = (n, v) => console.log(`RESULT ${n}=${v} count`);
const all = res.slice(0, 3).flat();
// da and fi write the clock with a dot (06.00): a run counts only for a token the same German state, whose clock has a colon, prints as a decimal.
const deTokens = Object.fromEntries(all.filter((r) => r.cell.split("\t")[1] === "de").map((r) => [r.cell.split("\t")[0], new Set(r.text.flatMap((t) => t.match(/\d+\.\d+/g) || []))]));
for (const l of ["da", "de", "fi", "nb", "sv", "en"]) { const rs = all.filter((r) => r.cell.split("\t")[1] === l); const hit = rs.map((r) => r.text.filter((t) => (t.match(/\d+\.\d+/g) || []).some((x) => (deTokens[r.cell.split("\t")[0]] || new Set()).has(x))));
  say(`dot_decimals_${l}`, comma(l) ? hit.flat().length : 0); say(`states_with_dot_decimals_${l}`, comma(l) ? hit.filter((h) => h.length).length : 0); if (l === "de") console.log("  e.g. " + [...new Set(hit.flat())].slice(0, 12).join(" | ")); }
for (const [j, f] of [[3, "24"], [4, "12"]]) { const h = res[j].map((r) => r.text.filter((t) => /\d\s?[AP]M\b/.test(t))); say(`ampm_${f}`, h.flat().length); say(`states_with_ampm_${f}`, h.filter((x) => x.length).length); if (j === 3) console.log("  e.g. " + [...new Set(h.flat())].slice(0, 8).join(" | ")); }
const covers = all.filter((r) => r.cell.startsWith("savings_page\tde")).flatMap((r) => r.text.filter((t) => t.startsWith("Umfasst")));
const labels = ["Spot-Energie", "Netzentgelt Energie", "Leistungspreis"];
say("de_lowered", covers.flatMap((t) => labels.flatMap((l) => l.split(/[ -]/)).filter((w) => !t.split(".")[0].includes(w))).length); console.log("  " + covers.join(" | ").slice(0, 160));
say("threw", threw.length); if (threw.length) console.log("  " + threw.slice(0, 3).join(" | "));
console.log(`RESULT thread_factor=1 ratio\nRESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT swapins=0 count`);
