// D4-s1-74 harness: .whatif .wi-field rows overflow .dlg-body at 375x812 (no flex-wrap, nowrap label).
// Metric: count of language cells (da,de,en,fi,nb,sv) at 375x812 where any .wi-field overflows .dlg-body
//         clientWidth (px), and max horizontal overflow in px.
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/wi_field_overflow.mjs
// Expected: langs_overflowing=5 count (da,de,en,fi,nb; sv fits), max_overflow_px=86.0 px (fi),
//           null_control_1280=0 count; with --perturb: langs_overflowing=0 count, max_overflow_px=0.0 px (to_zero).
//           Tolerance: exact for counts, ±1.0 px.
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
const { HOUR, planStates } = rig;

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
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-wi-ov-"));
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
  // In-memory perturbation: allow .wi-field and its label span to wrap within the narrow dialog
  const a1 = `.whatif .wi-field {\n        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);\n      }`;
  const r1 = `.whatif .wi-field {\n        display: flex; flex-wrap: wrap; align-items: center; gap: var(--hpo-space-2, 8px); max-width: 100%;\n      }`;
  const a2 = `.whatif .wi-field > span { white-space: nowrap; }`;
  const r2 = `.whatif .wi-field > span { white-space: normal; }`;
  if (!cardSrc.includes(a1) || !cardSrc.includes(a2)) throw new Error("perturbation anchor not found");
  cardSrc = cardSrc.replace(a1, r1).replace(a2, r2);
}

const swap0 = readSwapins();
const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 375, height: 812 } });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();

  let langsOv = 0;
  let maxOv = 0;
  let null1280 = 0;

  for (const [w, h] of [[375, 812], [1280, 800]]) {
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
        c.hass = { states, language: lang, themes: { darkMode: false } };
        c._onCardClick({});
        const body = c.shadowRoot.querySelector(".dlg-body");
        const bodyR = body.getBoundingClientRect().left + body.clientWidth;
        const fields = [...body.querySelectorAll(".whatif .wi-field")];
        let worst = 0, worstLabel = "";
        for (const f of fields) {
          const ov = f.getBoundingClientRect().right - bodyR;
          if (ov > worst) { worst = ov; worstLabel = (f.textContent || "").trim().replace(/\s+/g, " ").slice(0, 40); }
        }
        return {
          bodyOver: +Math.max(0, body.scrollWidth - body.clientWidth).toFixed(1),
          fieldOver: +Math.max(0, worst).toFixed(1),
          worstLabel,
        };
      }, { vars: THEME_LIGHT, states: planStates(plan), lang });
      if (w === 375) {
        if (res.bodyOver > 0.5 || res.fieldOver > 0.5) langsOv += 1;
        maxOv = Math.max(maxOv, res.bodyOver, res.fieldOver);
        console.log(`  375 ${lang}: bodyOver=${res.bodyOver}px fieldOver=${res.fieldOver}px label="${res.worstLabel}"`);
      } else if (res.bodyOver > 0.5 || res.fieldOver > 0.5) {
        null1280 += 1;
      }
    }
  }

  await ctx.close();
  console.log(`RESULT perturbed=${PERTURB ? 1 : 0} flag`);
  console.log(`RESULT langs_overflowing=${langsOv} count`);
  console.log(`RESULT max_overflow_px=${maxOv} px`);
  console.log(`RESULT null_control_1280=${null1280} count`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
} finally {
  await browser.close();
  if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
}
