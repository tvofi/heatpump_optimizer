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
//   offscale_font   HTML text runs whose computed font-size is not one of
//                   the card's CARD_SCALE_TOKENS --hpo-text-* steps x the
//                   nearest ancestor --hpo-type-scale (+-0.26 px).
//   offtoken_text   HTML text runs whose computed colour (alpha composited is
//                   NOT applied) is none of the theme's --hpo-* literals nor HA
//                   theme variables.
//   lane_marks      a full-strength (fill-opacity >= 0.5) lane slot's fill
//                   composited over --hpo-plot, against --hpo-plot; RESULT
//                   counts (key, theme) groups whose minimum is under 3:1.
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
const FROZEN = Date.parse(M.plan.dhw_plan.forecast[0].t) + 6 * M.HOUR;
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
// The card_drift.mjs states the grid does not name, ported to browser drives
// (helpers sliced from tests/card_drift.mjs's source at run time). Those with a
// grid equivalent are mapped in DRIFT_MAP and not re-driven.
const DRIFT_MAP = { plan_inline: "live_default", expanded_plan: "live_default_expanded", draft_dirty_menu_open: "draft_menu_open",
  draft_mid_drag: "draft_menu_open", picker_open_filtered: "picker_twins", layout_editing_dragged: "layout_editing",
  layout_editing_tidy: "layout_editing", reduced_motion: "(every cell runs reducedMotion: reduce)", editor_schema: "(not rendered: needs HA ha-form)" };
{
  const rig = await import(pathToFileURL(path.join(repo, "tests/card_rig.mjs")).href);
  const ds = fs.readFileSync(path.join(repo, "tests/card_drift.mjs"), "utf8");
  const grab = (name) => { const i = ds.indexOf(`const ${name} = `); if (i < 0) throw new Error(`REFUSE: card_drift.mjs has no ${name}`);
    const j = ds.indexOf("\n};\n", i); return ds.slice(i, j + 3); };
  const helperSrc = ["woodFuelStates", "awayPlanStates", "scheduleStates", "sharedStepStates", "setupStates", "boostPlanStates"].map(grab).join("\n");
  const H = new Function("planStates", "setupSensorStates", "DEFAULT_SPACE", "DEFAULT_DHW", "HOUR",
    helperSrc + "\nreturn { woodFuelStates, awayPlanStates, scheduleStates, sharedStepStates, setupStates, boostPlanStates };")(
    rig.planStates, rig.setupSensorStates, rig.DEFAULT_SPACE, rig.DEFAULT_DHW, rig.HOUR);
  const P = M.plan, ps = () => rig.planStates(P), HOUR_ = rig.HOUR;
  const D = (name, o) => ({ name, config: {}, steps: [], service: false, ws: false, my: [], lang: "en", ...o });
  const open = [["cardClick"]];
  const savingsDrift = () => { const st = ps(); st["sensor.heat_pump_optimizer_monthly_savings"] = { state: "100.00", attributes: { unit_of_measurement: "SEK",
    savings_months: [{ month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, estimated: false },
      { month: "2026-02", baseline_sek: 800, actual_sek: 700, savings_sek: 100, savings_pct: 12, estimated: true }],
    receipts: [{ month: "2026-01", lines: { spot: { kwh: 1238, sek: 498 }, grid_fee: { kwh: 1238, sek: 74 }, capacity: { kwh: 0, sek: 40 }, space: { kwh: 900, sek: 360 }, savings_baseline: { kwh: 1300, sek: 646 } },
      basis: ["spot", "grid_fee", "capacity"], total_sek: 612, capacity_peak_kw: 5.8, compressor_starts: 212,
      reasons: { scheduled: { kwh: 200, sek: 96 }, cheap_price: { kwh: 900, sek: 312 } } }],
    plan_replay: { day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15,
      room: Array.from({ length: 97 }, (_, i) => 21 - 0.01 * i), cost: Array.from({ length: 97 }, (_, i) => 0.5 * i),
      measured: { t: [6, 12, 24], room: [20.7, 20.4, 20.0], cost: [13, 25, 50] } } } }; return st; };
  const weekly = () => { const st = ps(); st[rig.DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30";
    st[rig.DEFAULT_DHW].attributes.dhw_windows_spec = "weekdays 06:00-08:30, weekend 08:00-09:30"; return st; };
  const advEmpty = () => { const st = H.setupStates(P, rig.qaTopologies().base); st[rig.DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [] }; return st; };
  const hist = (o) => ({ entries: rig.realisticHistory(FROZEN, o) });
  states.push(
    D("x_plan_inline_sv", { states: ps(), lang: "sv-SE" }),
    D("x_plan_short_window", { states: ps(), config: { hours: 6 } }),
    D("x_custom_title_currency", { states: ps(), config: { title: "V\u00e4rme", currency: "EUR", hours: 48 } }),
    D("x_what_if_off", { states: ps(), config: { what_if: false }, steps: open }),
    D("x_expanded_zoomed", { states: ps(), steps: [["cardClick"], ["zoom", 0.25]] }),
    D("x_whatif_edited", { states: H.scheduleStates(P), config: { what_if: true }, steps: open, my: [["slider", ".wi-dhw-min", "42"], ["click", ".wi-add"]] }),
    D("x_whatif_weekly", { states: weekly(), config: { what_if: true }, steps: open }),
    D("x_shared_steps", { states: H.sharedStepStates(P), steps: open }),
    D("x_coarse_pointer", { states: ps(), steps: open, coarse: true }),
    D("x_setup_single_buffer", { states: H.setupStates(P, rig.qaTopologies().base), steps: [["cardClick"], ["page", "setup"]] }),
    D("x_setup_coil", { states: H.setupStates(P, rig.qaTopologies().coil), steps: [["cardClick"], ["page", "setup"]] }),
    D("x_savings_page_receipt", { states: savingsDrift(), steps: [["cardClick"], ["page", "savings"]] }),
    D("x_savings_empty", { states: ps(), steps: [["cardClick"], ["page", "savings"]] }),
    D("x_health_page_base", { states: H.setupStates(P, rig.qaTopologies().base), steps: [["cardClick"], ["page", "health"]] }),
    D("x_setup_not_published", { states: ps(), steps: [["cardClick"], ["page", "setup"]] }),
    D("x_advisor_empty", { states: advEmpty(), steps: [["cardClick"], ["page", "advisor"]] }),
    D("x_wood_whatif", { states: H.woodFuelStates(P, { cheaper: false, show_whatif: true, ready: true, slots: [] }), config: { what_if: true }, steps: open }),
    D("x_wood_lane_expanded", { states: H.woodFuelStates(P, { cheaper: false, show_whatif: true, ready: true,
      slots: [{ start: new Date(FROZEN + HOUR_).toISOString(), end: new Date(FROZEN + 3 * HOUR_).toISOString(), source: "detected" }] }), steps: open }),
    D("x_away_toggle", { states: H.awayPlanStates(P), steps: open }),
    D("x_boost_expiring", { states: H.boostPlanStates(P, FROZEN, { dhw: "ended", hours: 2 }) }),
    D("x_boost_no_dhw", { states: H.boostPlanStates(P, FROZEN, { dhw: null }) }),
    D("x_boost_running_sv", { states: H.boostPlanStates(P, FROZEN, { space: "on", dhw: "on" }), lang: "sv-SE" }),
    D("x_history_panned", { states: rig.withActuals(ps()), steps: open, hist: hist(), my: [["pan", 10]] }),
    D("x_history_deep_panned", { states: rig.withActuals(ps()), steps: open, hist: hist(), my: [["pan", 40]] }),
    D("x_history_no_power", { states: rig.withActuals(ps()), steps: open, hist: hist({ power: false }), my: [["pan", 20]] }),
    D("x_history_pending", { states: rig.withActuals(ps()), steps: open, hist: { pending: true }, my: [["pan", 10]] }),
  );
  globalThis.__histApiSrc = rig.historyApi.toString();
}
if (args.includes("--list")) { for (const s of states) console.log(s.name); process.exit(0); }
if (args.includes("--drift-map")) { for (const [k, v] of Object.entries(DRIFT_MAP)) console.log(`${k}\t${v}`); process.exit(0); }
const only = opt("--states", null);
const runStates = only ? states.filter((s) => only.split(",").includes(s.name)) : states;
const cardSrc = fs.readFileSync(opt("--card", M.CARD_SRC), "utf8");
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
      await page.evaluate(([coarse]) => { localStorage.clear(); sessionStorage.clear();
        if (coarse) { const mm = window.matchMedia.bind(window); window.matchMedia = (q) => /pointer:\s*coarse/.test(q) ? { matches: true, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} } : mm(q); } }, [!!st.coarse]);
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
      await page.evaluate(([lang, histSrc, hist]) => { const c = document.querySelector("heatpump-optimizer-card");
        if (hist) { if (hist.pending) c.hass.callApi = () => new Promise(() => {}); else { const historyApi = (0, eval)("(" + histSrc + ")"); c.hass.callApi = historyApi(hist.entries).callApi; } }
        if (lang !== "en") c.hass = { ...c.hass, language: lang }; }, [st.lang || "en", globalThis.__histApiSrc, st.hist || null]);
      await page.waitForTimeout(60);
      const { missed, hover } = await page.evaluate((s) => window.__p9.drive(s), st.steps);
      if (hover) { await page.mouse.move(hover.x, hover.y); await page.waitForTimeout(120); }
      const myMissed = await page.evaluate(async (ops) => { const c = document.querySelector("heatpump-optimizer-card"), root = c.shadowRoot, miss = [];
        for (const [op, a1, a2] of ops || []) {
          if (op === "slider") { const el = root.querySelector(a1); if (!el) { miss.push(op); continue; } el.value = a2; el.dispatchEvent(new Event("input", { bubbles: true, composed: true })); }
          else if (op === "click") { const el = root.querySelector(a1); if (!el) { miss.push(op + " " + a1); continue; } el.click(); }
          else if (op === "pan") { c.view.panBy(-a1 * 3600000); }
          await new Promise((r) => setTimeout(r, 150)); }
        return miss; }, st.my || []);
      missed.push(...myMissed);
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
          paints.push({ key, where: "lane", fill: getComputedStyle(el).fill, stroke: "none", op: parseFloat(getComputedStyle(el).fillOpacity), cls: el.getAttribute("class") }); }
        const plotBg = getComputedStyle(card).getPropertyValue("--hpo-plot").trim();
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
        return { plotBg, hostFF, ffOff, chips, paints, runs, dialogScale, tok, page: card.dialog && card.dialog.page, open: !!dlg };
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
// The scale steps are the card's own CARD_SCALE_TOKENS --hpo-text-* values.
const scaleBlock = (cardSrc.match(/const CARD_SCALE_TOKENS = \{([\s\S]*?)\};/) || [])[1] || "";
const SCALE = [...scaleBlock.matchAll(/"--hpo-text-[\w-]+": "([\d.]+)px"/g)].map((m) => +m[1]);
if (!SCALE.length) { console.error("REFUSE: no --hpo-text-* steps in CARD_SCALE_TOKENS"); process.exit(2); }
console.log(`scale steps ${SCALE.join(",")}`);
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
// lane_mark_contrast: a lane slot's fill composited at its fill-opacity over
// the card's --hpo-plot surface, against that surface (WCAG 1.4.11, 3:1).
const rgbArr = (c) => { const h = (c.match(/#([0-9a-f]{6})/i) || [])[1]; if (h) return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); return (c.match(/[\d.]+/g) || []).slice(0, 3).map(Number); };
const L_ = (c) => { const v = c.map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
const CR = (a, b) => { const x = L_(a), y = L_(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
const laneC = {};
for (const d of dump) for (const p of (d.paints || []).filter((p) => p.where === "lane" && /^slot( |$)/.test(p.cls || ""))) {
  const bg = rgbArr(d.plotBg || "#ffffff"), fg = rgbArr(p.fill), a = isNaN(p.op) ? 1 : p.op;
  const r = CR(fg.map((v, i) => v * a + bg[i] * (1 - a)), bg); const k = `${p.key}|${d.theme}|op${a}`;
  if (!laneC[k] || r < laneC[k].r) laneC[k] = { r, at: d.tag, fill: p.fill, bg: d.plotBg }; }
for (const [k, v] of Object.entries(laneC).sort()) console.log(`LANE ${k} min ${v.r.toFixed(2)} (${v.fill} on ${v.bg}) at ${v.at}`);
// Counted: the full-strength slots (fill-opacity >= 0.5). The 0.35 locked/past
// slots are a deliberate fade and are printed, not counted.
const laneFull = Object.entries(laneC).filter(([k]) => parseFloat(k.split("|op")[1]) >= 0.5);
console.log(`RESULT lane_marks_below_3=${laneFull.filter(([, v]) => v.r < 3).length} lane_groups=${laneFull.length}`);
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
