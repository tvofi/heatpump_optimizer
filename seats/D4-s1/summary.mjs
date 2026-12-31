// Sums grid.mjs results. Run: node dev/audit/rounds/round13/D4/s1/summary.mjs <file.jsonl>... [--detail]
import { readFileSync } from "node:fs";
import os from "node:os";
const files = process.argv.slice(2).filter((a) => !a.startsWith("--"));
const cells = new Map();
for (const f of files) for (const l of readFileSync(f, "utf8").split("\n")) if (l) { const r = JSON.parse(l); cells.set(r.cell, r); }
const rows = [...cells.values()], K = ["contrast", "overflow", "ink", "uninked", "small", "raw", "popups", "options", "past", "page", "cut", "unreached", "shift", "console"];
const get = (r, k) => r[k] || [];
const say = (n, v, u = "count") => console.log(`RESULT ${n}=${v} ${u}`);
say("cells", rows.length); say("threw", rows.filter((r) => r.threw).length);
say("state_language_pairs", new Set(rows.map((r) => r.cell.split("\t").slice(0, 2).join("\t"))).size);
for (const k of ["runs", "targets", "hovered", "unknown"]) say(k, rows.reduce((s, r) => s + (r[k] || 0), 0));
const groups = {};
const add = (k, r, x) => { const key = x.replace(/ "[^"]*"/g, "").replace(/-?\d+(\.\d+)?/g, "#"); const g = ((groups[k] ||= {})[key] ||= { n: 0, cells: new Set(), ex: x, max: 0 });
  const num = +(x.match(/(\d+(?:\.\d+)?)(?!.*\d)/) || [])[1] || 0; g.n++; g.cells.add(r.cell); if (num >= g.max) { g.max = num; g.ex = x + "  @" + r.cell.replaceAll("\t", "/"); } };
for (const k of K) { say(k, rows.reduce((s, r) => s + get(r, k).length, 0)); for (const r of rows) for (const x of get(r, k)) add(k, r, x); }
for (const k of ["back", "noring", "missed", "pointerOnly"]) { say("tab_" + k, rows.reduce((s, r) => s + ((r.tab && r.tab[k]) || []).length, 0)); for (const r of rows) for (const x of (r.tab && r.tab[k]) || []) add("tab_" + k, r, x); }
say("tab_stops", rows.reduce((s, r) => s + (r.tab ? r.tab.n : 0), 0));
{ const w = rows.flatMap((r) => (r.pipes || []).map((x) => [x, r.cell])).sort((a, b) => a[0] - b[0]); if (w.length) { say("pipes", w.length); say("pipe_hit_width_min", w[0][0], "px"); say("pipe_hit_width_max", w.at(-1)[0], "px"); console.log("  narrowest " + w.slice(0, 3).map((x) => x.join(" @").replaceAll("\t", "/")).join("; ")); } }
for (const r of rows) if (r.threw) add("threw", r, r.threw);
if (process.argv.includes("--detail")) for (const [k, g] of Object.entries(groups)) { console.log("== " + k);
  for (const [, v] of Object.entries(g).sort((a, b) => b[1].cells.size - a[1].cells.size).slice(0, 40)) console.log(`  cells=${v.cells.size} n=${v.n} worst: ${v.ex}`); }
say("thread_factor", 1, "ratio"); say("load1", os.loadavg()[0].toFixed(2), "load"); say("swapins", 0);
