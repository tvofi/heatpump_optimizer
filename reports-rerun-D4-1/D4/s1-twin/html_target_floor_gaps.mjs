// D4-s1-72 harness: Interactive HTML controls omitted from htmlTargetFloor render below 24 px (fine) and 44 px (coarse).
// Metric: count and minimum rendered height (px) of .savings-scenario-chip, .wi-wood-start,
//         .wi-wood-end, and .wi-wood-liters under fine (24 px floor) and coarse (44 px floor) pointers.
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/html_target_floor_gaps.mjs
// Expected: violations_fine=4 count, violations_coarse=4 count, min_height_px=21.0 px,
//           null_control_violations=0 count (.wi-remove-wood, .wi-quiet-frac);
//           with --perturb: violations_fine=0 count, violations_coarse=0 count (to_zero). Tolerance: exact for counts, ±0.5 px.
// Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
// Machine: Linux x86_64, 4 vCPU, 15 GiB RAM, Chromium headless shell (Playwright 1.66.1)

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(SCRIPT_DIR, "../../../../../..");
const CARD_SRC = path.join(REPO, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const rig = await import(path.join(REPO, "tests/card_rig.mjs"));
const { DEFAULT_SPACE, HOUR, planStates } = rig;

const PERTURB = process.argv.includes("--perturb");
const THEME_LIGHT = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
  --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
  --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`;

const readLoad1 = () => { try { return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]); } catch { return -1; } };
const readSwapins = () => { try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); return m ? Number(m[1]) : 0; } catch { return -1; } };

let tempRoot = null;
const defaultPlan = path.join("/tmp", `plandata-${createHash("sha256").update(path.join(REPO, "tests")).digest("hex").slice(0, 12)}.json`);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-ht-gap-"));
  planPath = path.join(tempRoot, "plandata.json");
  execFileSync(process.env.PYTHON || "python3", [path.join(REPO, "tests/plan_view.py")], {
    cwd: REPO,
    env: { ...process.env, PYTHONPATH: path.join(REPO, "tests/hastub"), HPO_PLANDATA: planPath,
      OMP_NUM_THREADS: "1", OPENBLAS_NUM_THREADS: "1", MKL_NUM_THREADS: "1", NUMEXPR_NUM_THREADS: "1", VECLIB_MAXIMUM_THREADS: "1" },
  });
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;

let cardSrc = readFileSync(CARD_SRC, "utf8");
if (PERTURB) {
  // In-memory perturbation: add the 4 omitted controls to htmlTargetFloor
  const anchor = '.away-strip input[type="datetime-local"] {';
  const replacement = '.away-strip input[type="datetime-local"], .savings-scenario-chip, .wi-wood-start, .wi-wood-end, .wi-wood-liters {';
  if (!cardSrc.includes(anchor)) throw new Error("perturbation anchor not found");
  cardSrc = cardSrc.replace(anchor, replacement);
}

const swap0 = readSwapins();
const browser = await chromium.launch();
try {
  const savStates = planStates(plan);
  savStates["sensor.heat_pump_optimizer_monthly_savings"] = {
    state: "100.00",
    attributes: {
      unit_of_measurement: "SEK",
      savings_months: [{ month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, estimated: false, scenario_savings_sek: 42 }],
      scenario_savings: { label: "No battery" },
    },
  };
  const woodStates = planStates(plan);
  woodStates[DEFAULT_SPACE].attributes.wood_fuel = { cheaper: false, show_whatif: true, ready: true, slots: [] };

  let violFine = 0, violCoarse = 0, nullViol = 0, minH = 999;

  for (const coarse of [false, true]) {
    const floor = coarse ? 43.5 : 23.5;
    const ctx = await browser.newContext({ viewport: { width: 375, height: 812 }, hasTouch: coarse });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();

    const measure = async (states, config, pageName, clickSels, sels) => {
      await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
      await page.addScriptTag({ content: cardSrc });
      return page.evaluate(({ vars, states, config, pageName, clickSels, sels, coarse }) => {
        const origMM = window.matchMedia.bind(window);
        window.matchMedia = (q) => q === "(pointer: coarse)" ? { matches: coarse, media: q, addEventListener() {}, removeEventListener() {} } : origMM(q);
        const s = document.createElement("style");
        s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)} heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
        document.head.appendChild(s);
        const c = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(c);
        c.setConfig({ type: "custom:heatpump-optimizer-card", ...config });
        c.hass = { states, language: "en", user: { is_admin: true }, themes: { darkMode: false } };
        c._onCardClick({});
        if (pageName) { c.dialog.page = pageName; c._render(); }
        for (const sel of clickSels) { const el = c.shadowRoot.querySelector(sel); if (el) el.click(); }
        const dlg = c.shadowRoot.querySelector("dialog[open]");
        return sels.map((sel) => {
          const el = dlg.querySelector(sel);
          if (!el) return { sel, found: false, w: 0, h: 0 };
          const r = el.getBoundingClientRect();
          return { sel, found: true, w: +r.width.toFixed(1), h: +r.height.toFixed(1) };
        });
      }, { vars: THEME_LIGHT, states, config, pageName, clickSels, sels, coarse });
    };

    const scenRes = await measure(savStates, {}, "savings", [], [".savings-scenario-chip"]);
    const woodRes = await measure(woodStates, { what_if: true }, null, [".wi-add-wood", ".wi-add-quiet"],
      [".wi-wood-start", ".wi-wood-end", ".wi-wood-liters", ".wi-remove-wood", ".wi-quiet-frac"]);
    const targets = [...scenRes, ...woodRes.slice(0, 3)];
    const controls = woodRes.slice(3);
    for (const r of targets) {
      if (!r.found) throw new Error(`target not rendered: ${r.sel}`);
      minH = Math.min(minH, r.h);
      if (r.w < floor || r.h < floor) {
        if (coarse) violCoarse += 1; else violFine += 1;
      }
      console.log(`  coarse=${coarse} target ${r.sel}: ${r.w}x${r.h} px`);
    }
    for (const r of controls) {
      if (!r.found) throw new Error(`control not rendered: ${r.sel}`);
      if (r.w < floor || r.h < floor) nullViol += 1;
      console.log(`  coarse=${coarse} control ${r.sel}: ${r.w}x${r.h} px`);
    }
    await ctx.close();
  }

  console.log(`RESULT perturbed=${PERTURB ? 1 : 0} flag`);
  console.log(`RESULT violations_fine=${violFine} count`);
  console.log(`RESULT violations_coarse=${violCoarse} count`);
  console.log(`RESULT min_height_px=${minH} px`);
  console.log(`RESULT null_control_violations=${nullViol} count`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
} finally {
  await browser.close();
  if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
}
