// D6 harness: docs/dashboard-card.md claims vs the shipped card's executed behaviour.
// Run from the worktree root:  node <this file>
// Loads custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js in the
// test suite's DOM stub (tests/card_rig.mjs) and calls the card's own functions.
// Count key: one per doc unit whose claim the executed card contradicts.
import fs from "fs";
import path from "path";
import vm from "vm";
import { pathToFileURL } from "url";

const root = process.cwd();
const { makeCardContext, loadCard } = await import(pathToFileURL(path.join(root, "tests/card_rig.mjs")).href);
const src = fs.readFileSync(path.join(root, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
const doc = fs.readFileSync(path.join(root, "docs/dashboard-card.md"), "utf8");
const { ctx } = makeCardContext();
loadCard(ctx, src);
const ev = (code) => vm.runInContext(code, ctx);
const rows = [];
const row = (unit, ok, detail) => { rows.push({ unit, ok, detail }); };

// 1. "the same label renders around 6px in a dashboard column" (docs/dashboard-card.md#... "The chart is drawn in a fixed 900x380")
{
  const claim = /renders around (\d+)px in a dashboard column/.exec(doc);
  const claimed = claim ? Number(claim[1]) : null;
  // A typical dashboard column: 540 px of chart (FONT_BASE 10 units -> 6 px if merely stretched).
  const w = 540;
  const px = ev(`chartFontUnits(${w}, FONT_BASE) * ${w} / VIEW_W`);
  row("font_6px", claimed === null || Math.abs(px - claimed) < 1, `doc ~${claimed}px, card renders ${px.toFixed(2)}px at ${w}px column`);
}

// 2. "The card's one animation -- the zoom controls fading in -- is dropped entirely" under reduced motion.
{
  const claimed = /The card's one animation/.test(doc) ? 1 : null;
  const decl = [...src.matchAll(/transition:\s*([^;"`]+)[;"`]/g)].map((m) => m[1].trim()).filter((v) => v !== "none");
  row("one_animation", claimed === null || decl.length === claimed, `doc ${claimed}, card declares ${decl.length} animated transitions: ${decl.join(" | ")}`);
}

// 3. Keyboard section: "the overlay's close button and its Plan, Setup, Savings and Advisor tabs".
{
  const m = /its \*\*Plan\*\*,\s*\*\*Setup\*\*,\s*\*\*Savings\*\* and \*\*Advisor\*\* tabs/.exec(doc);
  const html = ev(`new ExpandedDialog({}).html({ title: "t", legend: "", body: "", pill: "" })`);
  const tabs = (html.match(/role="tab"/g) || []).length;
  row("tab_list", !m || tabs === 4, `doc lists 4 tabs, dialog renders ${tabs}`);
}

// 4. Config table: `show_stats` = "Show the headline row (projected savings, optimization score, plan narrative)".
{
  const m = /\| `show_stats`\s*\|[^\n]*Show the headline row \(projected savings, optimization score, plan narrative\)/.exec(doc);
  const plan = { forecast: () => [], resolveEntity: () => "x", stateOf: () => null, priceUnit: () => "SEK", currency: () => "SEK" };
  const indoor = { state: "21.0", attributes: {} };
  ctx.__p = plan; ctx.__i = indoor;
  const on = ev(`tilesHtml(__p, { show_stats: true }, __i, Date.now())`);
  const off = ev(`tilesHtml(__p, { show_stats: false }, __i, Date.now())`);
  const hidesTiles = on.includes('data-tile="indoor"') && off === "";
  row("show_stats_tiles", !m || !hidesTiles, `show_stats:false also removes the stat tiles: ${hidesTiles}`);
}

// 5. Advisor: "each row names the step that turns it on (for example Configure -> Savings vs comfort ...)".
{
  const m = /for example (Configure → [^)]*?)\s+for the price of a degree/.exec(doc);
  const shown = ev(`L("advisor.step_tuning")`);
  row("advisor_step_path", !m || shown === m[1].replace(/\s+/g, " "), `doc "${m && m[1]}", card names "${shown}"`);
}

// Null controls: true claims of the same kinds, read by the same machinery (must stay ok).
const nulls = [];
{
  const m = /fixed (\d+)x(\d+) coordinate system/.exec(doc);
  nulls.push({ unit: "null_viewbox", ok: !!m && Number(m[1]) === ev("VIEW_W") && Number(m[2]) === ev("VIEW_H"), detail: `doc ${m && m[0]}` });
  const html = ev(`new ExpandedDialog({}).html({ title: "t", legend: "", body: "", pill: "" })`);
  const five = /its five pages — Plan, Setup, Savings, Advisor, Health/.test(doc);
  nulls.push({ unit: "null_five_pages", ok: five && (html.match(/role="tab"/g) || []).length === 5, detail: "doc five pages" });
  const pills = /`2 h`, `4 h`, `6 h` and `8 h`/.test(doc) && JSON.stringify(ev("BOOST_PILL_HOURS")) === "[2,4,6,8]";
  nulls.push({ unit: "null_boost_pills", ok: pills, detail: "doc 2/4/6/8 h pills" });
}
for (const r of nulls) console.log(`${r.ok ? "ok  " : "FAIL"} ${r.unit}: ${r.detail}`);
console.log(`NULL checked=${nulls.length} mismatches=${nulls.filter((r) => !r.ok).length}`);
const bad = rows.filter((r) => !r.ok);
for (const r of rows) console.log(`${r.ok ? "ok  " : "FAIL"} ${r.unit}: ${r.detail}`);
console.log(`RESULT checked=${rows.length} mismatches=${bad.length}`);
