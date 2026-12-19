// D4 step M3 (professional look) harness, round 12 pre-intake, slice k3.
//
//   PYTHONPATH=tests/hastub HPO_PLANDATA=$T/plan.json python3 tests/plan_view.py
//   HPO_PLANDATA=$T/plan.json node dev/audit/rounds/round12/D4/m3_look.mjs [--card PATH] [--out DUMP.json] [--states a,b]
//
// Universe: every state of tests/card_browser.mjs's gridStates (the browser
// state catalogue; `--list` prints it) x {light, dark} x {375x812, 1280x800}.
// The state fixtures, drive steps and page instrument are tests/card_browser.mjs's
// own, sliced out of its source at run time (lines before its main body), so
// this harness drives exactly the cells the P9 grid does.
// Instrumented symbols: the production card's custom element
// (heatpump-optimizer-card, cardStyleBlock / renderChart / SlotEditor.laneSpecs
// / SCENARIO_SAVINGS_CSS), measured through getComputedStyle.
// Count keys (what each RESULT counts, on the value the page paints):
//   font_family_off  visible text-bearing elements and form controls (range,
//                   checkbox, radio inputs excluded: they draw no text) whose
//                   computed font-family differs from the card host's.
//   series_colours  distinct computed paint colours per (series key, theme),
//                   over chart marks (.series[data-key]), legend dots
//                   (.chip[data-key] .dot) and editor lane slots (.slot in the
//                   lane whose .lane[data-channel] shares its y; dhw->dhw_slots,
//                   space->space_slots). RESULT series_split = number of
//                   (key, theme) with more than one colour.
//   offscale_font   HTML text runs whose computed font-size is not
//                   {12,13,14,15,18} px x the dialog's --hpo-type-scale.
//   offtoken_text   HTML text runs whose computed colour (alpha composited is
//                   NOT applied) is none of the theme's --hpo-* literals nor HA
//                   theme variables.
//   chip_active     contrast of .savings-scenario-chip.active text on its fill.
// Thread pin: single Chromium, no parallelism. Temp paths: $HPO_PLANDATA only.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, "../../../../..");
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const tmp = path.dirname(process.env.HPO_PLANDATA || "/tmp/x");
// Build the module: card_browser.mjs up to its main body + an export line.
const src = fs.readFileSync(path.join(repo, "tests/card_browser.mjs"), "utf8").split("\n");
const mainAt = src.findIndex((l) => l.startsWith("const solarForecast = plan.space_plan.forecast"));
if (mainAt < 0) { console.error("REFUSE: cannot find card_browser.mjs main body"); process.exit(2); }
let head = src.slice(0, mainAt).join("\n")
  .replace(/from "\.\/card_rig\.mjs"/, `from ${JSON.stringify(pathToFileURL(path.join(repo, "tests/card_rig.mjs")).href)}`)
  .replace(/const __dirname = path\.dirname\(fileURLToPath\(import\.meta\.url\)\);/, `const __dirname = ${JSON.stringify(path.join(repo, "tests"))};`)
  .replace(/process\.argv\[2\]/, "process.env.HPO_PLANDATA");
head += "\nexport { gridStates, instrument, THEMES, plan, CARD_SRC, chromium, HOUR, CARD_TOKENS_PLACEHOLDER };\n";
head = head.replace("CARD_TOKENS_PLACEHOLDER", "planPath");
const modPath = path.join(tmp, `m3_cb_${process.pid}.mjs`);
fs.writeFileSync(modPath, head);
const M = await import(pathToFileURL(modPath).href);
fs.unlinkSync(modPath);
const states = M.gridStates(M.plan);
// Three states the grid does not reach: the Savings page with scenario
// savings (chip toggle drawn active by default), and its two banners.
{
  const { planStates } = await import(pathToFileURL(path.join(repo, "tests/card_rig.mjs")).href);
  const months = (scen) => [
    { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, ...(scen ? { scenario_savings_sek: 60, scenario_savings_pct: 6.7, scenario_coverage: 1 } : {}) },
    { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: -12, savings_pct: -1.7, ...(scen ? { scenario_savings_sek: 5, scenario_savings_pct: 0.7, scenario_coverage: 1 } : {}) }];
  const sav = (rows, meta) => ({ ...planStates(M.plan), "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1",
    attributes: { unit_of_measurement: "SEK", savings_months: rows, ...(meta ? { scenario_savings: meta } : {}) } } });
  const X = (name, st) => ({ name, config: {}, service: false, ws: false, states: st, steps: [["cardClick"], ["page", "savings"]] });
  states.push(X("x_savings_scenario", sav(months(true), { status: "ok" })));
  states.push(X("x_savings_scenario_banner", sav(months(false), { status: "currency_mismatch" })));
  states.push(X("x_savings_empty_banner", sav([], { status: "entity_unavailable" })));
}
if (args.includes("--list")) { for (const s of states) console.log(s.name); process.exit(0); }
const only = opt("--states", null);
const runStates = only ? states.filter((s) => only.split(",").includes(s.name)) : states;
const cardSrc = fs.readFileSync(opt("--card", M.CARD_SRC), "utf8");
const FROZEN = Date.parse(M.plan.dhw_plan.forecast[0].t) + 6 * M.HOUR;
const PAGE = `<!doctype html><html><head><meta charset="utf-8"><style id="theme"></style></head><body></body></html>`;
const VPS = opt("--vps", null) ? opt("--vps").split(",").map((v) => v.split("x").map(Number)) : [[375, 812], [1280, 800]];
const browser = await M.chromium.launch();
const dump = [];
let threw = 0;
for (const theme of ["light", "dark"]) for (const vp of VPS) {
  const ctx = await browser.newContext({ viewport: { width: vp[0], height: vp[1] }, colorScheme: theme, reducedMotion: "reduce" });
  await ctx.clock.setFixedTime(FROZEN);
  await ctx.route("http://hpo.test/**", (r) => r.fulfill({ contentType: "text/html", body: PAGE }));
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e.message).slice(0, 120)));
  for (const st of runStates) {
    const tag = `${st.name}/${theme}/${vp[0]}`;
    errors.length = 0;
    try {
      await page.goto("http://hpo.test/");
      await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
      await page.addScriptTag({ content: cardSrc });
      await page.addScriptTag({ content: `(${M.instrument.toString()})();` });
      await page.evaluate(([themeCss, w, cfg, states2, svc, dark, ws]) => {
        document.getElementById("theme").textContent =
          `html{${themeCss};background:var(--primary-background-color)}` +
          `body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
          `heatpump-optimizer-card{display:block;width:${w}px}`;
        if (!customElements.get("ha-card")) {
          customElements.define("ha-card", class extends HTMLElement {
            constructor() { super(); this.attachShadow({ mode: "open" }).innerHTML =
              "<style>:host{background:var(--ha-card-background,var(--card-background-color,white));color:var(--primary-text-color);box-sizing:border-box;border-radius:12px;border:1px solid var(--divider-color,#e0e0e0);display:block;position:relative;}</style><slot></slot>"; }
          });
        }
        const c = document.createElement("heatpump-optimizer-card");
        c.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
        const hass = { states: states2, language: "en", themes: { darkMode: dark } };
        if (svc === "fail") hass.callService = async () => { throw new Error("Service call failed"); };
        else if (svc) hass.callService = async () => ({ response: { prompt: "Brief preview", results: {}, applied: { space: { expires_at: new Date(Date.now() + 5 * 3600000).toISOString() } } } });
        if (ws) hass.callWS = async (m) => ({ entity_id: m.entity_id, config_entry_id: "grid-entry" });
        c.hass = hass;
        document.body.appendChild(c);
      }, [M.THEMES[theme], vp[0] - 16, st.config, st.states, st.service, theme === "dark", st.ws]);
      await page.waitForTimeout(60);
      const { missed, hover } = await page.evaluate((s) => window.__p9.drive(s), st.steps);
      if (hover) { await page.mouse.move(hover.x, hover.y); await page.waitForTimeout(120); }
      const m = await page.evaluate(() => {
        const card = document.querySelector("heatpump-optimizer-card");
        const root = card.shadowRoot;
        const dlg = root.querySelector("dialog[open]");
        const scope = dlg && dlg.matches(":modal") ? dlg : root;
        const vis = (el) => { if (!el.getClientRects().length) return false; const cs = getComputedStyle(el);
          if (cs.visibility !== "visible" || cs.display === "none") return false;
          for (let n = el; n && n !== root; n = n.parentElement) if (parseFloat(getComputedStyle(n).opacity) < 0.02) return false; return true; };
        const desc = (el) => (el.tagName.toLowerCase() + ((el.getAttribute("class") || "").trim() ? "." + el.getAttribute("class").trim().split(/\s+/).join(".") : "")).slice(0, 70);
        const paints = [];
        for (const el of scope.querySelectorAll(".series[data-key]")) if (vis(el)) { const cs = getComputedStyle(el);
          paints.push({ key: el.dataset.key, where: "chart", fill: cs.fill, stroke: cs.stroke, sw: cs.strokeWidth }); }
        for (const el of scope.querySelectorAll(".chip[data-key] .dot")) if (vis(el)) { const cs = getComputedStyle(el);
          paints.push({ key: el.closest(".chip").dataset.key, where: "legend", fill: cs.backgroundColor, stroke: cs.borderColor }); }
        const lanes = [...scope.querySelectorAll("rect.lane[data-channel]")].map((l) => ({ ch: l.dataset.channel, y: l.getAttribute("y") }));
        for (const el of scope.querySelectorAll("rect.slot, rect.slot-past")) if (vis(el)) {
          const lane = lanes.find((l) => l.y === el.getAttribute("y")); if (!lane) continue;
          const key = { dhw: "dhw_slots", space: "space_slots", wood: "wood" }[lane.ch] || lane.ch;
          paints.push({ key, where: "lane", fill: getComputedStyle(el).fill, stroke: "none" }); }
        const runs = [];
        const dialogScale = dlg ? getComputedStyle(dlg).getPropertyValue("--hpo-type-scale").trim() : "";
        for (const el of scope.querySelectorAll("*")) {
          if (el instanceof SVGElement || ["STYLE", "SCRIPT", "OPTION"].includes(el.tagName)) continue;
          const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
          if (!own.length || !vis(el)) continue;
          const r = document.createRange(); r.selectNodeContents(own[0]); const rc = r.getBoundingClientRect();
          if (rc.width < 0.5) continue;
          const cs = getComputedStyle(el);
          let scale = 1; for (let n = el; n && n !== root; n = n.parentElement) { const v = getComputedStyle(n).getPropertyValue("--hpo-type-scale").trim(); if (v) { scale = parseFloat(v); break; } }
          runs.push({ d: desc(el), t: own.map((n) => n.textContent).join("").replace(/\s+/g, " ").trim().slice(0, 40),
            fs: parseFloat(cs.fontSize), fw: cs.fontWeight, color: cs.color, bg: cs.backgroundColor, ff: cs.fontFamily.slice(0, 40),
            top: rc.top, bottom: rc.bottom, left: rc.left, scale, inDialog: !!(dlg && dlg.contains(el)) });
        }
        const tok = {}; const hs = getComputedStyle(card);
        for (const n of ["--hpo-text", "--hpo-text-2", "--hpo-ink", "--hpo-ink-2", "--hpo-accent", "--hpo-ok", "--hpo-warn", "--hpo-crit", "--hpo-primary", "--hpo-on-primary", "--hpo-heat"]) tok[n] = hs.getPropertyValue(n).trim();
        const lumOf = (c) => { const v = (c.match(/[\d.]+/g) || []).map(Number).slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
        const chips = [...scope.querySelectorAll(".savings-scenario-chip.active, .savings-scenario-banner")].filter(vis).map((el) => { const cs = getComputedStyle(el);
          const a = lumOf(cs.color), b = lumOf(cs.backgroundColor); return { d: desc(el), color: cs.color, bg: cs.backgroundColor, fs: parseFloat(cs.fontSize), ratio: (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) }; });
        const hostFF = getComputedStyle(card).fontFamily;
        const ffOff = [...scope.querySelectorAll("button, select, input, textarea, label, a, span, div, td, th, p, li, h1, h2, h3, h4, summary")].filter((el) => vis(el) && !(el.tagName === "INPUT" && /^(range|checkbox|radio|color)$/.test(el.type)) && !el.closest("code, pre, .asst-answer") && getComputedStyle(el).fontFamily !== hostFF && !/monospace/.test(getComputedStyle(el).fontFamily))
          .map((el) => ({ d: desc(el) + (el.type ? `[type=${el.type}]` : ""), ff: getComputedStyle(el).fontFamily + " " + getComputedStyle(el).fontSize }));
        return { hostFF, ffOff, chips, paints, runs, dialogScale, tok, page: card.dialog && card.dialog.page, open: !!dlg };
      });
      dump.push({ tag, state: st.name, theme, vp: vp[0], missed, errors: [...errors], ...m });
    } catch (e) { threw++; dump.push({ tag, state: st.name, theme, vp: vp[0], threw: String(e.message || e).slice(0, 200) }); }
  }
  await ctx.close();
}
await browser.close();
// ---- metrics -------------------------------------------------------------
const norm = (c) => (c || "").replace(/\s+/g, "");
const series = {};
for (const d of dump) for (const p of d.paints || []) {
  const c = norm(p.where === "chart" && p.fill === "none" ? p.stroke : p.fill);
  if (!c || c === "none" || c === "rgba(0,0,0,0)") continue;
  const k = `${p.key}|${d.theme}`; series[k] = series[k] || {}; (series[k][c] = series[k][c] || new Set()).add(`${p.where}@${d.state}`);
}
const split = Object.entries(series).filter(([, v]) => Object.keys(v).length > 1);
console.log(`cells=${dump.length} threw=${threw} states=${runStates.length}`);
for (const [k, v] of split) console.log(`SPLIT ${k}: ` + Object.entries(v).map(([c, s]) => `${c} x${s.size} [${[...s].slice(0, 3).join(",")}]`).join(" | "));
console.log(`RESULT series_split=${split.length}`);
const SCALE = [12, 13, 14, 15, 18];
const off = {};
let runsN = 0;
for (const d of dump) for (const r of d.runs || []) { runsN++;
  const ok = SCALE.some((s) => Math.abs(s * r.scale - r.fs) < 0.26);
  if (!ok) { const k = `${r.d} ${r.fs}px(scale ${r.scale})`; (off[k] = off[k] || new Set()).add(d.state); } }
for (const [k, v] of Object.entries(off).sort()) console.log(`OFFSCALE ${k} in ${v.size} state(s): ${[...v].slice(0, 4).join(",")}`);
console.log(`RESULT offscale_font_selectors=${Object.keys(off).length} text_runs=${runsN}`);
const hex = (s) => { const m = s.match(/#([0-9a-f]{6})/i); return m ? m[0].toLowerCase() : null; };
const rgbOf = (h) => `rgb(${parseInt(h.slice(1, 3), 16)},${parseInt(h.slice(3, 5), 16)},${parseInt(h.slice(5, 7), 16)})`;
const offTok = {};
for (const d of dump) {
  const allowed = new Set(Object.values(d.tok || {}).map((v) => { const h = hex(v); return h ? rgbOf(h) : norm(v); }));
  for (const v of (M.THEMES[d.theme].match(/#[0-9a-f]{6}/gi) || [])) allowed.add(rgbOf(v.toLowerCase()));
  for (const r of d.runs || []) { const c = norm(r.color).replace(/^rgba\((\d+,\d+,\d+),1\)$/, "rgb($1)");
    if (!allowed.has(c)) { const k = `${d.theme} ${r.d} ${c}`; (offTok[k] = offTok[k] || new Set()).add(d.state); } }
}
for (const [k, v] of Object.entries(offTok).sort()) console.log(`OFFTOKEN ${k} in ${v.size}: ${[...v].slice(0, 4).join(",")}`);
console.log(`RESULT offtoken_text_selectors=${Object.keys(offTok).length}`);
const errs = dump.filter((d) => d.errors && d.errors.length).map((d) => `${d.tag}: ${d.errors[0]}`);
for (const e of errs.slice(0, 10)) console.log(`PAGEERROR ${e}`);
console.log(`RESULT page_errors=${errs.length}`);
const missedN = dump.filter((d) => d.missed && d.missed.length);
for (const d of missedN.slice(0, 10)) console.log(`MISSED ${d.tag}: ${d.missed.join(";")}`);
console.log(`RESULT missed_cells=${missedN.length}`);
const ffOff = {};
for (const d of dump) for (const f of d.ffOff || []) { const k = `${f.d} [${f.ff}] vs host [${d.hostFF}]`; (ffOff[k] = ffOff[k] || new Set()).add(d.state); }
for (const [k, v] of Object.entries(ffOff).sort()) console.log(`FONTFAMILY ${k} in ${v.size}: ${[...v].slice(0, 4).join(",")}`);
console.log(`RESULT font_family_off_selectors=${Object.keys(ffOff).length}`);
const chipRows = dump.flatMap((d) => (d.chips || []).filter((c) => c.d.includes("chip")).map((c) => ({ ...c, tag: d.tag })));
for (const c of chipRows) console.log(`CHIP ${c.tag} ${c.d} color ${c.color} on ${c.bg} ${c.fs}px ratio ${c.ratio.toFixed(2)}`);
const chipLow = chipRows.filter((c) => c.ratio < 4.5);
console.log(`RESULT chip_active_cells=${chipRows.length} chip_active_below_4_5=${chipLow.length} chip_active_min_ratio=${chipRows.length ? Math.min(...chipRows.map((c) => c.ratio)).toFixed(2) : "na"}`);
for (const d of dump) for (const c of (d.chips || []).filter((c) => c.d.includes("banner"))) console.log(`BANNER ${d.tag} bg ${c.bg} color ${c.color} ${c.fs}px`);
if (opt("--out", null)) fs.writeFileSync(opt("--out"), JSON.stringify(dump));
