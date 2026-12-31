// D4.M3 SVG scaling, Savings percent spacing, notice-banner consistency, and D4-s3-03 check.
// Metric: count of sub-12 px rendered SVG text nodes in replay/setup diagrams, percent-spacing mismatches on Savings/STRINGS/translations, and notice-banner property divergences.
// Run: HPO_PLANDATA=<path> node dev/audit/rounds/round13/D4/s3-twin/m3_svg_and_consistency.mjs
// Expected: svg_sub12_count>0 (min ~9.00 px at 620x800), savings_pct_view_mismatches=6, banner_divergent_props=4; all perturbed counts drop to 0 (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 headless Chromium).
// Perturbation: built-in perturbed arm enforces min-width>=viewBox and >=12px SVG font-size, normalizes receiptHtml % formatting & catalogues, and aligns .savings-scenario-banner with sibling notices.
// Note: runs from repository root; writes nothing unless --out is passed.

import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  DEFAULT_SPACE, HOUR,
  planStates, setupSensorStates, qaTopologies,
} from "../../../../../../tests/card_rig.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(__dirname, "../../../../../..");
const CARD_SRC = path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");

function parseArg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i >= 0 && i + 1 < process.argv.length ? process.argv[i + 1] : fallback;
}

const outPath = parseArg("--out", null);
const testsDir = path.join(repo, "tests");
const defaultPlan = path.join(
  os.tmpdir(),
  `plandata-${createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
const planPath = parseArg("--plan", process.env.HPO_PLANDATA || defaultPlan);
if (!existsSync(planPath)) {
  console.error(`FAIL: plan payload ${planPath} not found; run PYTHONPATH=tests/hastub python3 tests/plan_view.py first`);
  process.exit(1);
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const basePlan = planStates(plan);
const setupSensors = setupSensorStates();
const qa = qaTopologies();
const LIGHT_CSS = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;--card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);`;

async function launchBrowser() {
  try {
    return await chromium.launch({ headless: true });
  } catch (err) {
    if (process.env.CHROME_EXECUTABLE) {
      return await chromium.launch({ headless: true, executablePath: process.env.CHROME_EXECUTABLE });
    }
    throw err;
  }
}

function readSwapins() {
  try {
    const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m);
    return m ? Number(m[1]) : 0;
  } catch {
    return 0;
  }
}

// Static audit of card STRINGS and HA strings.json / translations/*.json percent spacing
function auditPctCatalogues() {
  const src = readFileSync(CARD_SRC, "utf8");
  const sIdx = src.indexOf("const STRINGS = {");
  const eIdx = src.indexOf("function L(key, vars)", sIdx);
  const STRINGS = new Function(`${src.slice(sIdx, eIdx)}; return STRINGS;`)();
  const cardStrings = {};
  for (const [lang, table] of Object.entries(STRINGS)) {
    let sp = 0, nosp = 0;
    const nospKeys = [];
    for (const [k, v] of Object.entries(table)) {
      for (const m of String(v).matchAll(/(\{pct\}|\d+)(\s*)%/g)) {
        if (m[2].length) sp++;
        else { nosp++; nospKeys.push(k); }
      }
    }
    cardStrings[lang] = { spaced: sp, unspaced: nosp, unspacedKeys: nospKeys };
  }
  const baseDir = path.join(repo, "custom_components/heatpump_optimizer");
  const files = [
    path.join(baseDir, "strings.json"),
    ...readdirSync(path.join(baseDir, "translations")).filter((f) => f.endsWith(".json")).sort().map((f) => path.join(baseDir, "translations", f)),
  ];
  const haCats = {};
  for (const fn of files) {
    const txt = readFileSync(fn, "utf8");
    haCats[path.basename(fn)] = {
      spaced: (txt.match(/\d %/g) || []).length,
      unspaced: (txt.match(/\d%/g) || []).length,
    };
  }
  return { cardStrings, haCats };
}

const browser = await launchBrowser();
const results = { baseline_sha: "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", svg: [], svgPerturbed: [], pctViews: [], banner: null, bannerPerturbed: null, d4s303: [] };
const LANGS = ["da", "de", "en", "fi", "nb", "sv"];
const VPS = [[375, 812], [620, 800], [768, 1024], [1280, 800]];

try {
  // 1. SVG scaling & D4-s3-03 check across viewports
  for (const perturb of [false, true]) {
    for (const vp of VPS) {
      const ctx = await browser.newContext({ viewport: { width: vp[0], height: vp[1] } });
      await ctx.clock.setFixedTime(FROZEN);
      const page = await ctx.newPage();
      await page.route("http://hpo.local/", (r) => r.fulfill({ status: 200, contentType: "text/html; charset=utf-8", body: "<!doctype html><html><head></head><body></body></html>" }));
      await page.goto("http://hpo.local/");
      await page.evaluate((c) => {
        const s = document.createElement("style");
        s.textContent = `html{${c}} body{margin:0;padding:12px;background:#fff;font-family:"Liberation Sans",Arial,sans-serif} ha-card{display:block;background:#fff} heatpump-optimizer-card{display:block;width:100%}`;
        document.head.appendChild(s);
      }, LIGHT_CSS);
      await page.addScriptTag({ path: CARD_SRC });

      const out = await page.evaluate(async ({ vp, perturb, basePlan, setupSensors, qa, DEFAULT_SPACE }) => {
        const clone = (x) => JSON.parse(JSON.stringify(x));
        const wf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        const mount = (states, cfg = {}, lang = "en") => {
          localStorage.clear();
          document.querySelectorAll("heatpump-optimizer-card").forEach((e) => e.remove());
          const el = document.createElement("heatpump-optimizer-card");
          document.body.appendChild(el);
          el.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
          el.hass = { states, language: lang, themes: { darkMode: false } };
          return el;
        };
        const applyPerturb = (c) => {
          if (!perturb) return;
          const st = document.createElement("style");
          st.textContent = `.replay { overflow-x: auto; } .replay > svg { min-width: 600px !important; } .setup-canvas { overflow-x: auto; } .setup-canvas svg { min-width: 720px !important; }`;
          c.shadowRoot.appendChild(st);
          for (const t of c.shadowRoot.querySelectorAll('.replay svg text[font-size="11"]')) t.setAttribute("font-size", "12");
        };

        // Savings replay SVG
        const sv = clone(basePlan);
        sv["sensor.heat_pump_optimizer_monthly_savings"] = {
          state: "100",
          attributes: {
            unit_of_measurement: "SEK",
            savings_months: [{ month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5 }],
            receipts: [{ month: "2026-01", lines: { spot: { kwh: 1000, sek: 500 } }, basis: ["spot"], total_sek: 500, compressor_starts: 100 }],
            plan_replay: {
              day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15,
              room: Array.from({ length: 97 }, (_, i) => 21 - 0.01 * i),
              cost: Array.from({ length: 97 }, (_, i) => 0.5 * i),
              measured: { t: [6, 12], room: [20.7, 20.4], cost: [13, 25] },
            },
          },
        };
        const c1 = mount(sv); c1._onCardClick({}); c1.dialog.page = "savings"; c1._render(); await wf();
        applyPerturb(c1); await wf();
        const rSvg = c1.shadowRoot.querySelector(".replay > svg");
        const rr = rSvg.getBoundingClientRect(), rvb = rSvg.viewBox.baseVal;
        const rScale = rr.width / rvb.width;
        const rNodes = [...rSvg.querySelectorAll("text")].map((t) => ({
          raw: parseFloat(getComputedStyle(t).fontSize),
          ren: Math.round(parseFloat(getComputedStyle(t).fontSize) * rScale * 100) / 100,
        }));

        // Setup SVG
        const st = { ...clone(basePlan), ...clone(setupSensors) };
        st[DEFAULT_SPACE].attributes.setup_topology = clone(qa.base);
        const c2 = mount(st); c2._onCardClick({}); c2.dialog.page = "setup"; c2._render(); await wf();
        applyPerturb(c2); await wf();
        const sSvg = c2.shadowRoot.querySelector(".setup-svg");
        const sr = sSvg.getBoundingClientRect(), svb = sSvg.viewBox.baseVal;
        const sScale = sr.width / svb.width;
        const sNodes = [...sSvg.querySelectorAll("text")].filter((t) => t.textContent.trim()).map((t) => ({
          cls: t.getAttribute("class") || "",
          raw: parseFloat(getComputedStyle(t).fontSize),
          ren: Math.round(parseFloat(getComputedStyle(t).fontSize) * sScale * 100) / 100,
        }));

        // D4-s3-03 check (non-perturbed only)
        let d4s303 = null;
        if (!perturb && vp[0] === 375) {
          const hit = c2.shadowRoot.querySelector(".setup-hit");
          if (hit) hit.dispatchEvent(new MouseEvent("click", { bubbles: true }));
          await wf();
          const spNote = c2.shadowRoot.querySelector(".sp-note");
          const tog = c2.shadowRoot.querySelector(".layout-edit-toggle");
          if (tog) tog.click();
          await wf();
          const lv = c2.shadowRoot.querySelector(".layout-verdict");
          d4s303 = { spNote: spNote ? getComputedStyle(spNote).fontSize : null, layoutVerdict: lv ? getComputedStyle(lv).fontSize : null };
        }

        return {
          vp: `${vp[0]}x${vp[1]}`,
          replay: { w: Math.round(rr.width), vbW: rvb.width, scale: Math.round(rScale * 1000) / 1000, sub12: rNodes.filter((n) => n.ren < 11.99).length, minRen: Math.min(...rNodes.map((n) => n.ren)), maxRen: Math.max(...rNodes.map((n) => n.ren)) },
          setup: { w: Math.round(sr.width), vbW: svb.width, scale: Math.round(sScale * 1000) / 1000, sub12: sNodes.filter((n) => n.ren < 11.99).length, minRen: Math.min(...sNodes.map((n) => n.ren)), maxRen: Math.max(...sNodes.map((n) => n.ren)) },
          d4s303,
        };
      }, { vp, perturb, basePlan, setupSensors, qa, DEFAULT_SPACE });

      (perturb ? results.svgPerturbed : results.svg).push(out);
      if (out.d4s303) results.d4s303.push({ vp: out.vp, ...out.d4s303 });
      await ctx.close();
    }
  }

  // 2. Savings tab percent spacing across all 6 languages + notice banner consistency
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  await page.route("http://hpo.local/", (r) => r.fulfill({ status: 200, contentType: "text/html; charset=utf-8", body: "<!doctype html><html><head></head><body></body></html>" }));
  await page.goto("http://hpo.local/");
  await page.evaluate((c) => {
    const s = document.createElement("style");
    s.textContent = `html{${c}} body{margin:0;padding:12px;background:#fff;font-family:"Liberation Sans",Arial,sans-serif} ha-card{display:block;background:#fff} heatpump-optimizer-card{display:block;width:100%}`;
    document.head.appendChild(s);
  }, LIGHT_CSS);
  await page.addScriptTag({ path: CARD_SRC });

  const viewCheck = await page.evaluate(async ({ LANGS, basePlan, DEFAULT_SPACE }) => {
    const clone = (x) => JSON.parse(JSON.stringify(x));
    const wf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const mount = (states, cfg = {}, lang = "en") => {
      localStorage.clear();
      document.querySelectorAll("heatpump-optimizer-card").forEach((e) => e.remove());
      const el = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(el);
      el.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
      el.hass = { states, language: lang, themes: { darkMode: false } };
      return el;
    };
    const pctViews = [];
    for (const lang of LANGS) {
      const sv = clone(basePlan);
      sv["sensor.heat_pump_optimizer_monthly_savings"] = {
        state: "100",
        attributes: {
          unit_of_measurement: "SEK",
          savings_months: [{ month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, scenario_savings_sek: 210, scenario_savings_pct: 26.2, scenario_estimated: true, scenario_coverage: 0.7 }],
          scenario_savings: { status: "entity_unavailable" },
          receipts: [{ month: "2026-01", lines: { spot: { kwh: 1000, sek: 500 } }, basis: ["spot"], total_sek: 500, compressor_starts: 100 }],
        },
      };
      const c = mount(sv, { show_scenario_savings: true }, lang);
      c._onCardClick({}); c.dialog.page = "savings"; c._render(); await wf();
      const rec = (c.shadowRoot.querySelector(".receipt")?.textContent || "").match(/\d+(\s*)%/);
      const tbl = (c.shadowRoot.querySelector(".savings-table tbody td:nth-child(5)")?.textContent || "").match(/\d+(\s*)%/);
      pctViews.push({
        lang,
        receipt: rec ? rec[0] : null,
        table: tbl ? tbl[0] : null,
        mismatch: !!(rec && tbl && rec[1].length !== tbl[1].length),
      });
    }

    // Notice banner comparison: .wood-alert, .space-blocked-alert, .hist-note vs .savings-scenario-banner
    const props = (el) => {
      const cs = getComputedStyle(el);
      return { fontSize: cs.fontSize, padding: cs.padding, borderRadius: cs.borderRadius, borderLeftWidth: cs.borderLeftWidth };
    };
    const wSt = clone(basePlan);
    wSt[DEFAULT_SPACE].attributes.wood_fuel = { cheaper: true, show_whatif: true, ready: true, slots: [] };
    const cw = mount(wSt); await wf();
    const wood = props(cw.shadowRoot.querySelector(".wood-alert"));

    const bSt = clone(basePlan);
    bSt[DEFAULT_SPACE].attributes.space_blocked = true;
    const cb = mount(bSt); await wf();
    const blocked = props(cb.shadowRoot.querySelector(".space-blocked-alert"));

    const hSt = clone(basePlan);
    const ch = mount(hSt, {}, "en");
    ch.hass = { ...ch.hass, callApi: async () => [] };
    ch._onCardClick({}); ch.view.panBy(-10 * 3600000);
    await new Promise((r) => setTimeout(r, 25)); await wf();
    const histEl = ch.shadowRoot.querySelector(".hist-note");
    const hist = histEl ? props(histEl) : null;

    const sSt = clone(basePlan);
    sSt["sensor.heat_pump_optimizer_monthly_savings"] = { state: "0", attributes: { savings_months: [], scenario_savings: { status: "entity_unavailable" } } };
    const cs = mount(sSt, { show_scenario_savings: true }); cs._onCardClick({}); cs.dialog.page = "savings"; cs._render(); await wf();
    const scenEl = cs.shadowRoot.querySelector(".savings-scenario-banner");
    const scenBefore = props(scenEl);
    const diffCount = (a, b) => Object.keys(a).filter((k) => a[k] !== b[k]).length;

    const pStyle = document.createElement("style");
    pStyle.textContent = `.savings-scenario-banner { font-size: var(--hpo-text-sm, 13px) !important; padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px) !important; border-radius: 0 !important; border-left: 3px solid var(--hpo-warn, #8a5a00) !important; }`;
    cs.shadowRoot.appendChild(pStyle);
    await wf();
    const scenAfter = props(scenEl);

    return {
      pctViews,
      banner: { wood, blocked, hist, scen: scenBefore, divergentProps: diffCount(wood, scenBefore) },
      bannerPerturbed: { scen: scenAfter, divergentProps: diffCount(wood, scenAfter) },
    };
  }, { LANGS, basePlan, DEFAULT_SPACE });

  results.pctViews = viewCheck.pctViews;
  results.banner = viewCheck.banner;
  results.bannerPerturbed = viewCheck.bannerPerturbed;
  await ctx.close();
} finally {
  await browser.close();
}

const pctCats = auditPctCatalogues();
const totalSub12 = results.svg.reduce((n, r) => n + r.replay.sub12 + r.setup.sub12, 0);
const totalSub12Pert = results.svgPerturbed.reduce((n, r) => n + r.replay.sub12 + r.setup.sub12, 0);
const minSvgRen = Math.min(...results.svg.flatMap((r) => [r.replay.minRen, r.setup.minRen]));
const minSvgRenPert = Math.min(...results.svgPerturbed.flatMap((r) => [r.replay.minRen, r.setup.minRen]));
const viewMismatches = results.pctViews.filter((r) => r.mismatch).length;
const viewMismatchesPert = results.pctViews.map((r) => {
  const normRec = r.receipt ? r.receipt.replace(/\s+%/, "%") : r.receipt;
  return { ...r, receipt: normRec, mismatch: !!(normRec && r.table && /(\s*)%/.exec(normRec)[1].length !== /(\s*)%/.exec(r.table)[1].length) };
}).filter((r) => r.mismatch).length;
const enStringsMinority = Math.min(pctCats.haCats["strings.json"].spaced, pctCats.haCats["strings.json"].unspaced);
const cardStringsUnspaced = Object.values(pctCats.cardStrings).reduce((n, x) => n + x.unspaced, 0);

if (outPath) writeFileSync(outPath, JSON.stringify({ ...results, pctCats, viewMismatchesPert }, null, 2));

console.log(`RESULT svg_sub12_count=${totalSub12} count`);
console.log(`RESULT svg_min_rendered_px=${minSvgRen} px`);
console.log(`RESULT svg_perturbed_sub12_count=${totalSub12Pert} count`);
console.log(`RESULT svg_perturbed_min_rendered_px=${minSvgRenPert} px`);
console.log(`RESULT savings_pct_view_mismatches=${viewMismatches} count`);
console.log(`RESULT savings_pct_perturbed_view_mismatches=${viewMismatchesPert} count`);
console.log(`RESULT card_strings_unspaced_pct=${cardStringsUnspaced} count`);
console.log(`RESULT strings_json_pct_spaced=${pctCats.haCats["strings.json"].spaced} count`);
console.log(`RESULT strings_json_pct_unspaced=${pctCats.haCats["strings.json"].unspaced} count`);
console.log(`RESULT strings_json_pct_minority=${enStringsMinority} count`);
console.log(`RESULT banner_divergent_props=${results.banner.divergentProps} count`);
console.log(`RESULT banner_perturbed_divergent_props=${results.bannerPerturbed.divergentProps} count`);
console.log(`RESULT d4_s3_03_sp_note=${results.d4s303[0]?.spNote ?? "n/a"} px`);
console.log(`RESULT d4_s3_03_layout_verdict=${results.d4s303[0]?.layoutVerdict ?? "n/a"} px`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`);
console.log(`RESULT thread_factor=1.00 ratio`);
console.log(`RESULT swapins=${readSwapins()} count`);
for (const r of results.svg) console.log(`  SVG ${r.vp} replay(sub12=${r.replay.sub12},min=${r.replay.minRen},max=${r.replay.maxRen}) setup(sub12=${r.setup.sub12},min=${r.setup.minRen},max=${r.setup.maxRen})`);
console.log(`  BANNER wood=${JSON.stringify(results.banner.wood)} scen=${JSON.stringify(results.banner.scen)}`);
