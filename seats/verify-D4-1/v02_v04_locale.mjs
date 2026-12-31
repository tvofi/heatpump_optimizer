// D4-s1-02, D4-s1-04. Metric 02: visible texts on the default tile and plan dialog that CHANGE when the profile's number_format / time_format changes (0 = ignored),
//   beside the texts holding a decimal point, and AM/PM texts, under a profile that asks for a comma / 24 h. Metric 04: words of each receipt label
//   that lose a capital in "covers", over all seven publishable lines, per language (a fault only where the language capitalises nouns: de).
// Run: node $HOME/verify-D4-1/v02_v04_locale.mjs
import { chromium, LANGS, mount, states, PLAN, say, tail } from "./vlib.mjs";
const b = await chromium.launch(), page = await b.newPage({ viewport: { width: 1280, height: 1100 } });
const texts = () => page.evaluate(() => { const o = [], w = (n) => { for (const c of n.childNodes) { if (c.nodeType === 3) { const s = c.textContent.replace(/\s+/g, " ").trim(), p = c.parentElement; if (s && p.getClientRects().length && !/^(STYLE|TITLE|SCRIPT)$/i.test(p.tagName)) o.push(s); } else if (c.nodeType === 1) w(c); } }; w(card.shadowRoot); return o; });
for (const view of [null, "plan"]) for (const lang of ["de", "sv", "en"]) {
  const base = { language: lang, number_format: "language", time_format: "language" }, seen = {};
  for (const [n, l] of [["default", base], ["comma24", { ...base, number_format: "decimal_comma", time_format: "24" }], ["point12", { ...base, number_format: "comma_decimal", time_format: "12" }]]) { await mount(page, { st: states(), lang, view, locale: l }); seen[n] = await texts(); }
  const c = seen.comma24, v = view || "tile", dot = c.filter((s) => /\d\.\d/.test(s) && !/\d\.\d+\.\d/.test(s));
  say(`changed_by_locale_${v}_${lang}`, c.filter((s, i) => s !== seen.point12[i]).length); say(`dot_under_comma_${v}_${lang}`, dot.length); say(`ampm_under_24h_${v}_${lang}`, c.filter((s) => /\d\s?[AP]M\b/.test(s)).length); say(`texts_${v}_${lang}`, c.length);
  if (lang === "de") console.log("  " + dot.slice(0, 8).join(" | "));
}
const KEYS = ["spot", "grid_fee", "capacity", "immersion", "dhw_booster", "backup_heater", "wear"];
for (const lang of LANGS) { const st = states(); st["sensor.heat_pump_optimizer_monthly_savings"] = { state: "100", attributes: { unit_of_measurement: "SEK", savings_months: [{ month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5 }], receipts: [{ month: "2026-01", basis: KEYS, total_sek: 600, compressor_starts: 5, lines: Object.fromEntries(KEYS.map((k) => [k, { kwh: 100, sek: 50 }])) }] } };
  await mount(page, { st, lang, view: "savings" }); const t = await texts(); const labels = await page.evaluate(() => [...card.shadowRoot.querySelectorAll(".receipt-table tr td:first-child")].map((x) => x.textContent.trim()));
  const s = t.find((x) => labels.length && x.toLowerCase().includes(labels[0].toLowerCase() + ",") ) || "", first = s.split(". ")[0];
  const lost = labels.flatMap((l) => l.split(/[ -]/).slice(lang === "de" ? 0 : 1)).filter((w) => /^\p{Lu}/u.test(w) && !first.includes(w));
  say(`inner_capitals_lost_${lang}`, lost.length); if (lang === "de") console.log("  " + first + " | table: " + labels.join(", ")); }
await b.close(); tail();
