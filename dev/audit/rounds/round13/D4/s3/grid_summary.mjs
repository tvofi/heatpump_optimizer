// D4-s3 grid summary (step D4.M3): consistency counts over the whole render grid.
// METRIC: per property of D4-criteria P3/P4 and M3, the number of rendered cells that break it.
// RUN: node dev/audit/rounds/round13/D4/s3/grid_summary.mjs <rows.jsonl ...>   (rows from render_grid.mjs)
// EXPECT: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
import fs from "node:fs";
const rows = process.argv.slice(2).flatMap((f) => fs.readFileSync(f, "utf8").trim().split("\n").map((l) => JSON.parse(l)));
const res = (n, v, u = "count") => console.log(`RESULT ${n}=${v} ${u}`);
res("cells", rows.length); res("state_language_pairs", new Set(rows.map((r) => r.st + "|" + r.lang)).size);
res("threw", rows.filter((r) => r.threw).length); res("cells_with_console_error", rows.filter((r) => r.log).length);
const colours = new Map(), norm = (s) => s.slice(2, 5).find((c) => c && c !== "none" && !/rgba\(0, 0, 0, 0\)|rgb\(0, 0, 0\)/.test(c));
let headRows = 0, headBad = 0; const empty = new Map(), sizes = new Map(), raw = new Set(), tips = {};
for (const r of rows) { if (!r.m) continue;
  for (const s of r.m.series) { const c = norm(s), k = `${r.theme} ${s[0]}`; if (c) (colours.get(k) || colours.set(k, new Map()).get(k)).set(c, r.key); }
  for (const [row, v] of r.m.rows) { const by = new Map(); for (const x of v.filter(Boolean)) by.set(x.top, [...(by.get(x.top) || []), x]);
    for (const g of by.values()) { if (g.length < 2) continue; headRows += 1; const b = g.map((x) => x.base); if (Math.max(...b) - Math.min(...b) > 0.5 || new Set(g.map((x) => x.px)).size > 1) headBad += 1; } }
  for (const t of r.m.texts) { if (t.c === "div.empty") (empty.get(r.theme) || empty.set(r.theme, new Set()).get(r.theme)).add(`${t.px}/${t.col}/${t.w}`);
    if (!t.k) (sizes.get(t.px) || sizes.set(t.px, new Set()).get(t.px)).add(t.c);
    if (/\{\w+\}|undefined|NaN|\bnull\b(?! )|\[object/.test(t.t) && !/ikke null/.test(t.t)) raw.add(`${r.key}: ${t.t}`); }
  if (/hover/.test(r.st)) { const k = `${r.st}_${r.vp}`; tips[k] = (tips[k] || 0) + (r.m.tip.length ? 1 : 0); } }
const split = [...colours].filter(([, m]) => m.size > 1); res("series_keys_with_two_colours_in_a_theme", split.length, `of ${colours.size}`); for (const [k, m] of split) console.log("  " + k, [...m].map((x) => x.join(" @ ")).join(" ; "));
res("headline_rows_misaligned", headBad, `of ${headRows}`);
for (const [t, s] of empty) res(`empty_state_styles_${t}`, s.size, [...s].join(" ; "));
res("html_font_sizes", sizes.size, [...sizes.keys()].sort((a, b) => a - b).join(","));
res("raw_placeholder_texts", raw.size); for (const x of [...raw].slice(0, 5)) console.log("  " + x);
for (const [k, v] of Object.entries(tips)) res(`tooltips_shown_${k}`, v, `of ${rows.filter((r) => `${r.st}_${r.vp}` === k).length}`);
const ed = rows.filter((r) => r.st === "editor_schema" && r.text), labels = (l) => { const e = ed.find((r) => r.lang === l); return e ? JSON.stringify(JSON.parse(e.text).schema) : ""; };
res("editor_schema_languages_rendered", new Set(ed.map((r) => r.lang)).size); console.log("  de schema: " + labels("de").slice(0, 500));
