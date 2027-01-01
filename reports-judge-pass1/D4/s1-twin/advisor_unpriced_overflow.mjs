// D4-s1-71 harness: Advisor page 2nd+ unpriced .fact-row overflow past button and dialog.
// Metric: max horizontal overflow in px of .fact-value right edge past its owning .fact-row
//         (and dialog.expanded) across all 6 languages x 3 viewports (375x812, 768x1024, 1280x800).
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/advisor_unpriced_overflow.mjs
// Expected: max_btn_overflow_px=703.0 px (de, 375x812), max_dlg_overflow_px=672.0 px,
//           rows_overflowing=12 count (6 langs x {375,768}), null_control=0.0 px (1st unpriced row);
//           with --perturb: max_btn_overflow_px=0.0 px (to_zero), rows_overflowing=0. Tolerance: ±1.0 px.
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
const { DEFAULT_SPACE, HOUR, planStates, setupSensorStates, qaTopologies } = rig;

const PERTURB = process.argv.includes("--perturb");
const LANGS = ["da", "de", "en", "fi", "nb", "sv"];
const VIEWPORTS = [[375, 812], [768, 1024], [1280, 800]];
const THEME_LIGHT = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
  --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
  --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`;

const readLoad1 = () => { try { return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]); } catch { return -1; } };
const readSwapins = () => { try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); return m ? Number(m[1]) : 0; } catch { return -1; } };

let tempRoot = null;
const defaultPlan = path.join("/tmp", `plandata-${createHash("sha256").update(path.join(REPO, "tests")).digest("hex").slice(0, 12)}.json`);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-adv-ov-"));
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
  // In-memory perturbation: generalize adjacent-sibling `+` to `~` (or add `.unpriced` class)
  const before = ".fact-unpriced-head + .fact-row .fact-value,";
  const after = ".fact-unpriced-head ~ .fact-row .fact-value,";
  if (!cardSrc.includes(before)) throw new Error("perturbation anchor not found");
  cardSrc = cardSrc.replace(before, after);
}

const swap0 = readSwapins();
const states = { ...planStates(plan), ...setupSensorStates() };
states[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
states[DEFAULT_SPACE].attributes.sensor_advisor = {
  basis: "history",
  candidates: [
    { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
    { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
    { key: "outdoor_temp_entity", label: "Outdoor temperature", priced: false, reason: "weather_backed" },
  ],
};

const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 375, height: 812 } });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();

  let maxBtnOver = 0;
  let maxDlgOver = 0;
  let nullFirstOver = 0;
  let rowsOverflowing = 0;
  let nonAdminOver = 0;

  for (const [w, h] of VIEWPORTS) {
    await page.setViewportSize({ width: w, height: h });
    for (const lang of LANGS) {
      await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
      await page.addScriptTag({ content: cardSrc });
      const res = await page.evaluate(({ vars, states, lang }) => {
        const s = document.createElement("style");
        s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)} heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
        document.head.appendChild(s);
        const c = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(c);
        c.setConfig({ type: "custom:heatpump-optimizer-card" });
        c.hass = { states, language: lang, user: { is_admin: true }, themes: { darkMode: false } };
        c._onCardClick({});
        c.dialog.page = "advisor";
        c._render();
        const dlg = c.shadowRoot.querySelector("dialog[open]");
        const measureRow = (key) => {
          const row = dlg.querySelector(`.fact-row[data-key="${key}"]`);
          const fv = row.querySelector(".fact-value");
          const btnOver = fv.getBoundingClientRect().right - row.getBoundingClientRect().right;
          const dlgOver = fv.getBoundingClientRect().right - dlg.getBoundingClientRect().right;
          return { btnOver: +Math.max(0, btnOver).toFixed(1), dlgOver: +Math.max(0, dlgOver).toFixed(1), fs: getComputedStyle(fv).fontSize };
        };
        return { first: measureRow("dhw_temp_entity"), second: measureRow("outdoor_temp_entity") };
      }, { vars: THEME_LIGHT, states, lang });
      maxBtnOver = Math.max(maxBtnOver, res.second.btnOver);
      maxDlgOver = Math.max(maxDlgOver, res.second.dlgOver);
      nullFirstOver = Math.max(nullFirstOver, res.first.btnOver);
      if (res.second.btnOver > 0.5) rowsOverflowing += 1;
      console.log(`  ${w}x${h} ${lang}: first=${res.first.btnOver}px (${res.first.fs}) second_btn=${res.second.btnOver}px second_dlg=${res.second.dlgOver}px (${res.second.fs})`);
    }
  }

  // Non-admin (<div> instead of <button>) check at 375x812 en
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
  await page.addScriptTag({ content: cardSrc });
  nonAdminOver = await page.evaluate(({ vars, states }) => {
    const s = document.createElement("style");
    s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)} heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
    document.head.appendChild(s);
    const c = document.createElement("heatpump-optimizer-card");
    document.body.appendChild(c);
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states, language: "en", user: { is_admin: false }, themes: { darkMode: false } };
    c._onCardClick({});
    c.dialog.page = "advisor";
    c._render();
    const row = c.shadowRoot.querySelector('div.fact-row[data-key="outdoor_temp_entity"]');
    const fv = row.querySelector(".fact-value");
    return +Math.max(0, fv.getBoundingClientRect().right - row.getBoundingClientRect().right).toFixed(1);
  }, { vars: THEME_LIGHT, states });

  await ctx.close();
  console.log(`RESULT perturbed=${PERTURB ? 1 : 0} flag`);
  console.log(`RESULT max_btn_overflow_px=${maxBtnOver} px`);
  console.log(`RESULT max_dlg_overflow_px=${maxDlgOver} px`);
  console.log(`RESULT non_admin_en_375_overflow_px=${nonAdminOver} px`);
  console.log(`RESULT rows_overflowing=${rowsOverflowing} count`);
  console.log(`RESULT null_control_first_row_overflow_px=${nullFirstOver} px`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
} finally {
  await browser.close();
  if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
}
