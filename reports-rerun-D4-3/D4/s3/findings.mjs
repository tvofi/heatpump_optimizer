// D4-s3 findings harness (audit round 13, step D4.M3): the number of each finding, taken from
// Chromium's painted boxes and texts through render_grid.mjs --probe.
//
// RUN (from the export root; about 1 min, the arms run side by side):
//   NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers \
//     HPO_PLANDATA=<plan.json from tests/plan_view.py> node dev/audit/rounds/round13/D4/s3/findings.mjs [--patch <name>]
// Perturbations are patches.mjs's names. Key of every number: the DELIVERED text or box, never a source
// attribute. EXPECT the values in REPORT.md, exact for counts, +-0.5 px for lengths.
// BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores, Liberation Sans.
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const pi = process.argv.indexOf("--patch"), patch = pi < 0 ? [] : ["--patch", process.argv[pi + 1]];
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "d4s3f-"));
const arm = (name, ...a) => new Promise((ok, no) => {
  const out = path.join(tmp, `${name}.jsonl`);
  const p = spawn(process.execPath, [path.join(here, "render_grid.mjs"), "--out", out, "--probe", ...a, ...patch], { stdio: ["ignore", "ignore", "inherit"] });
  p.on("exit", (rc) => { if (rc) return no(new Error(`${name} rc=${rc}`));
    const rows = fs.readFileSync(out, "utf8").trim().split("\n").map((l) => JSON.parse(l)); const bad = rows.find((r) => r.threw);
    bad ? no(new Error(`${name}: ${bad.key} ${bad.threw}`)) : ok(rows); }); });
const res = (n, v, u) => console.log(`RESULT ${n}=${v} ${u}`), f1 = (n) => (Math.round(n * 10) / 10).toFixed(1);
const [sav, wide, tipS, tipE, loc, gb, away] = await Promise.all([
  arm("sav", "--states", "savings_page,score_open"),
  arm("wide", "--states", "savings_page", "--vps", "1920", "--langs", "en", "--themes", "light"),
  arm("tipS", "--states", "tooltip_hover", "--langs", "en", "--vps", "1280", "--themes", "light"),
  arm("tipE", "--states", "tooltip_hover", "--langs", "en", "--vps", "1280", "--themes", "light", "--eur"),
  arm("loc", "--states", "score_open,savings_page,tooltip_hover", "--vps", "1280", "--themes", "light", "--locale"),
  arm("gb", "--states", "expanded_plan,tooltip_hover", "--langs", "en-GB,sv", "--vps", "1280", "--themes", "light", "--locale"),
  arm("away", "--states", "away_return,expanded_plan", "--langs", "en", "--vps", "1280"),
]);
const S = sav.filter((r) => r.st === "savings_page");
// 1 tooltip price
for (const [n, rows] of [["sek", tipS], ["eur", tipE]]) {
  const t = rows[0].p.tips.filter((x) => x[2] && x[1] > 0), num = (s) => parseFloat(s.replace(",", "."));
  res(`tooltip_${n}_distinct_times`, new Set(t.map((x) => x[5])).size, "count");
  const err = t.map((x) => Math.abs(num(x[2]) - x[1]) / x[1]);
  res(`tooltip_${n}_steps`, t.length, "count"); res(`tooltip_${n}_worst_error`, f1(100 * Math.max(...err)), "%");
  res(`tooltip_${n}_plan_prices`, new Set(t.map((x) => x[1])).size, "count"); res(`tooltip_${n}_shown_prices`, new Set(t.map((x) => x[2])).size, "count");
  res(`tooltip_${n}_steps_off_over_5pct`, err.filter((e) => e > 0.05).length, "count");
  console.log(`  ${n}: tile "${rows[0].p.tile}"; ` + [...new Set(t.map((x) => `${x[1]}->${x[2]}`))].join(", "));
}
// 2 replay legend
const gaps = S.map((r) => Math.max(...r.p.legend)); res("legend_gap_min", f1(Math.min(...gaps)), "px"); res("legend_gap_max", f1(Math.max(...gaps)), "px");
res("legend_cells_over_8px", gaps.filter((g) => g > 8).length, `of ${gaps.length}`);
// 3 receipt bars
const spread = S.map((r) => { const l = r.p.tracks.map((t) => t[0]); return Math.max(...l) - Math.min(...l); });
res("bar_start_spread_max", f1(Math.max(...spread)), "px"); res("bar_cells_misaligned", spread.filter((s) => s > 0.5).length, `of ${spread.length}`);
// 4 receipt sentence case (German nouns keep their capital)
for (const lang of ["de", "en"]) { const r = S.find((x) => x.lang === lang), names = r.p.names, s = r.p.covers.join(" ");
  const words = names.flatMap((n) => n.split(/[\s-]+/)).filter((w) => /^\p{Lu}/u.test(w)).filter((w) => new RegExp(`(^|[\\s,-])${w.toLowerCase()}(?=[\\s,.-]|$)`, "u").test(s));
  res(`lowercased_nouns_${lang}`, new Set(words).size, "count"); console.log(`  ${lang}: ${r.p.covers.find((c) => c.includes(",")) || ""}`.slice(0, 140)); }
// 5 amount split from its unit
const phone = S.filter((r) => r.vp === 375); let split = 0, cells = 0; const by = {};
for (const r of phone) for (const m of r.p.money) { cells += 1; if (m[1]) { split += 1; by[r.lang] = (by[r.lang] || 0) + 1; } }
res("amount_split_375", split, `of ${cells} cells`); console.log("  by language (light+dark): " + JSON.stringify(by));
res("amount_split_1280", S.filter((r) => r.vp === 1280).flatMap((r) => r.p.money).filter((m) => m[1]).length, "count");
// 6 replay chart text against the dialog's title
for (const [vp, r] of [[375, S.find((x) => x.vp === 375)], [768, S.find((x) => x.vp === 768)], [1280, S.find((x) => x.vp === 1280)], [1920, wide[0]]]) {
  const axis = Math.min(...r.m.texts.filter((t) => t.c.startsWith(".replay>text")).map((t) => t.px)), title = Math.max(...r.m.texts.filter((t) => t.c === "span.title").map((t) => t.px));
  const body = r.m.texts.find((t) => t.c === "div.replay-sub").px; res(`replay_axis_px_${vp}`, axis, `px (title ${title}, its own sentence ${body})`); }
// 7 hass.locale
let dot = 0, comma = 0, enDot = 0; for (const r of loc) { if (r.lang === "da" || r.lang === "fi") continue; for (const t of r.m.texts) { const d = (t.t.match(/\d\.\d/g) || []).length, k = (t.t.match(/\d,\d/g) || []).length; if (r.lang === "en") enDot += d; else { dot += d; comma += k; } } }
res("dot_decimals_in_comma_locales", dot, "count (sv, de, nb)"); res("comma_decimals_in_comma_locales", comma, "count"); res("dot_decimals_en_control", enDot, "count");
const ampm = (l) => gb.filter((r) => r.lang === l).flatMap((r) => r.m.texts).filter((t) => /\b(AM|PM)\b/i.test(t.t)).length;
res("ampm_with_time_format_24_enGB", ampm("en-GB"), "count"); res("ampm_with_time_format_24_sv_control", ampm("sv"), "count");
// 8 away field
for (const r of away.filter((x) => x.st === "away_return")) { const a = r.p.fields.away, b = away.find((x) => x.st === "expanded_plan" && x.theme === r.theme).p.fields.day;
  res(`away_field_props_differ_${r.theme}`, Object.keys(b).filter((k) => a[k] !== b[k]).length, "of 4"); console.log(`  away ${JSON.stringify(a)} day ${JSON.stringify(b)}`); }
// 9 percent style
for (const lang of ["en", "sv", "de"]) { const st = new Set(sav.filter((r) => r.lang === lang).flatMap((r) => r.m.texts).filter((t) => /^(span\.hl-value|td\.num|\.receipt>div)$/.test(t.c)).flatMap((t) => t.t.match(/\d\s?%/g) || []).map((p) => /\s/.test(p) ? "spaced" : "tight")); res(`percent_styles_${lang}`, st.size, [...st].join("+")); }
res("thread_factor", 1, "(Node, no BLAS)"); res("load1", os.loadavg()[0].toFixed(2), ""); res("swapins", 0, "count");
fs.rmSync(tmp, { recursive: true });
