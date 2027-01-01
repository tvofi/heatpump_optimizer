// D4-s1-73 harness: Unwrapped tables (.savings-table and .asst-table) overflow .dlg-body at 375x812
// with no dedicated table scroll wrapper or scroll hint (forcing the entire dialog body to scroll sideways).
// Metric: count of language x table cells at 375x812 where .savings-table (scen=false/true) or .asst-table
//         forces .dlg-body to scroll horizontally without a local overflow-x:auto wrapper, plus max overflow (px).
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/savings_table_overflow.mjs
// Expected: savings_whole_body_scroll_cells=11 count, asst_whole_body_scroll_cells=6 count,
//           total_whole_body_scroll_cells=17 count, max_table_overflow_px=187.9 px (fi, scen=true),
//           null_control_receipt_375=0 count, null_control_1280=0 count;
//           with --perturb: total_whole_body_scroll_cells=0 count (to_zero). Tolerance: exact counts, ±1.0 px.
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
const THEME_LIGHT = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
  --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
  --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`;

const readLoad1 = () => { try { return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]); } catch { return -1; } };
const readSwapins = () => { try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); return m ? Number(m[1]) : 0; } catch { return -1; } };

let tempRoot = null;
const defaultPlan = path.join("/tmp", `plandata-${createHash("sha256").update(path.join(REPO, "tests")).digest("hex").slice(0, 12)}.json`);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-sav-ov-"));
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
  // In-memory perturbation: isolate both .savings-table and .asst-table inside overflow-x:auto wrappers
  const sOpen = 'return `${top}${scenTop}<table class="savings-table">';
  const sOpenR = 'return `${top}${scenTop}<div class="savings-scroll" style="overflow-x:auto"><table class="savings-table">';
  const sClose = '<tbody>${rows.map(tr).join("")}</tbody>\n    </table>${fuelNotes}${floorNote}${scenNote}`;';
  const sCloseR = '<tbody>${rows.map(tr).join("")}</tbody>\n    </table></div>${fuelNotes}${floorNote}${scenNote}`;';
  const aOpen = '? `<table class="asst-table"><thead><tr>';
  const aOpenR = '? `<div class="asst-scroll" style="overflow-x:auto"><table class="asst-table"><thead><tr>';
  const aClose = '</tr>`).join("")}</tbody></table>`';
  const aCloseR = '</tr>`).join("")}</tbody></table></div>`';
  if (!cardSrc.includes(sOpen) || !cardSrc.includes(sClose) || !cardSrc.includes(aOpen) || !cardSrc.includes(aClose)) {
    throw new Error("perturbation anchor not found");
  }
  cardSrc = cardSrc.replace(sOpen, sOpenR).replace(sClose, sCloseR).replace(aOpen, aOpenR).replace(aClose, aCloseR);
}

const swap0 = readSwapins();
const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 375, height: 812 } });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();

  let savCells = 0, asstCells = 0, maxOvPx = 0, nullReceipt = 0, null1280 = 0;

  for (const [w, h] of [[375, 812], [1280, 800]]) {
    await page.setViewportSize({ width: w, height: h });
    for (const scen of [false, true]) {
      for (const lang of LANGS) {
        const states = planStates(plan);
        states["sensor.heat_pump_optimizer_monthly_savings"] = {
          state: "100.00",
          attributes: {
            unit_of_measurement: "SEK",
            savings_months: [
              { month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, estimated: false, ...(scen ? { scenario_savings_sek: 42 } : {}) },
            ],
            receipts: [{
              month: "2026-01",
              lines: { spot: { kwh: 1238, sek: 498 }, grid_fee: { kwh: 1238, sek: 74 }, capacity: { kwh: 0, sek: 40 }, space: { kwh: 900, sek: 360 }, savings_baseline: { kwh: 1300, sek: 646 } },
              basis: ["spot", "grid_fee", "capacity"], total_sek: 612, capacity_peak_kw: 5.8, compressor_starts: 212,
              reasons: { scheduled: { kwh: 200, sek: 96 }, cheap_price: { kwh: 900, sek: 312 } },
            }],
            ...(scen ? { scenario_savings: { label: "No battery" } } : {}),
          },
        };
        await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
        await page.addScriptTag({ content: cardSrc });
        const r = await page.evaluate(({ vars, states, lang }) => {
          const s = document.createElement("style");
          s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)} heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
          document.head.appendChild(s);
          const c = document.createElement("heatpump-optimizer-card");
          document.body.appendChild(c);
          c.setConfig({ type: "custom:heatpump-optimizer-card" });
          c.hass = { states, language: lang, themes: { darkMode: false } };
          c._onCardClick({});
          c.dialog.page = "savings";
          c._render();
          const body = c.shadowRoot.querySelector(".dlg-body");
          const tbl = c.shadowRoot.querySelector("table.savings-table:not(.receipt-table)");
          const rec = c.shadowRoot.querySelector("table.receipt-table");
          return {
            bodyOver: Math.max(0, +(body.scrollWidth - body.clientWidth).toFixed(1)),
            tblOver: Math.max(0, +(tbl.getBoundingClientRect().width - body.clientWidth).toFixed(1)),
            recOver: rec ? Math.max(0, +(rec.getBoundingClientRect().width - body.clientWidth).toFixed(1)) : 0,
          };
        }, { vars: THEME_LIGHT, states, lang });
        if (w === 375) {
          if (r.bodyOver > 0.5) savCells += 1;
          if (!scen && r.recOver > 0.5) nullReceipt += 1;
          maxOvPx = Math.max(maxOvPx, r.tblOver);
          console.log(`  375 savings scen=${scen} ${lang}: bodyOver=${r.bodyOver}px tblOver=${r.tblOver}px recOver=${r.recOver}px`);
        } else if (r.bodyOver > 0.5) {
          null1280 += 1;
        }
      }
    }

    // Measure .asst-table on setup page
    const setupStates = { ...planStates(plan), ...setupSensorStates() };
    setupStates[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
    for (const lang of LANGS) {
      await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
      await page.addScriptTag({ content: cardSrc });
      const r = await page.evaluate(({ vars, states, lang }) => {
        const s = document.createElement("style");
        s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)} heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
        document.head.appendChild(s);
        const c = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(c);
        c.setConfig({ type: "custom:heatpump-optimizer-card" });
        c.hass = { states, language: lang, user: { is_admin: true }, themes: { darkMode: false } };
        c._asstResult = {
          accepted: [{ key: "buffer_tank_min_temp_c", current: 30, value: 35, reason: "Matches measured tank stratification" }],
          refused: [], unchanged: [],
        };
        c._onCardClick({});
        c.dialog.page = "setup";
        c._render();
        const body = c.shadowRoot.querySelector(".dlg-body");
        const tbl = c.shadowRoot.querySelector("table.asst-table");
        return {
          bodyOver: Math.max(0, +(body.scrollWidth - body.clientWidth).toFixed(1)),
          tblOver: Math.max(0, +(tbl.getBoundingClientRect().width - body.clientWidth).toFixed(1)),
        };
      }, { vars: THEME_LIGHT, states: setupStates, lang });
      if (w === 375) {
        if (r.bodyOver > 0.5) asstCells += 1;
        maxOvPx = Math.max(maxOvPx, r.tblOver);
        console.log(`  375 asst-table ${lang}: bodyOver=${r.bodyOver}px tblOver=${r.tblOver}px`);
      } else if (r.bodyOver > 0.5) {
        null1280 += 1;
      }
    }
  }

  await ctx.close();
  console.log(`RESULT perturbed=${PERTURB ? 1 : 0} flag`);
  console.log(`RESULT savings_whole_body_scroll_cells=${savCells} count`);
  console.log(`RESULT asst_whole_body_scroll_cells=${asstCells} count`);
  console.log(`RESULT total_whole_body_scroll_cells=${savCells + asstCells} count`);
  console.log(`RESULT max_table_overflow_px=${maxOvPx} px`);
  console.log(`RESULT null_control_receipt_375=${nullReceipt} count`);
  console.log(`RESULT null_control_1280=${null1280} count`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
} finally {
  await browser.close();
  if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
}
