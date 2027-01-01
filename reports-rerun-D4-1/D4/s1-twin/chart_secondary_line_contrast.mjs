// D4-s1-75 harness: Non-primary smooth-line traces (stroke-opacity="0.7") fall below 3:1 contrast.
// Metric: count of rendered non-primary dashed smooth-line paths (dhw_temp_lo/hi and house_temp upper/lower)
//         whose composited stroke contrast against rect.panel is below 3.0:1 in light and dark themes,
//         plus minimum contrast ratio measured.
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/chart_secondary_line_contrast.mjs
// Expected: below_3_count=8 count (2 dhw_temp band edges + 2 house_temp zone lines x 2 themes),
//           min_ratio=2.74 ratio (dhw_temp dark), null_control_primary_below_3=0 count;
//           with --perturb: below_3_count=0 count (to_zero), min_ratio>=4.32 ratio. Tolerance: exact counts, ±0.05 ratio.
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
const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};

const readLoad1 = () => { try { return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]); } catch { return -1; } };
const readSwapins = () => { try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); return m ? Number(m[1]) : 0; } catch { return -1; } };

let tempRoot = null;
const defaultPlan = path.join("/tmp", `plandata-${createHash("sha256").update(path.join(REPO, "tests")).digest("hex").slice(0, 12)}.json`);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-sec-line-"));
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
  // In-memory perturbation: keep dashes as non-colour distinguisher, remove 0.7 opacity attenuation
  const before = `: \` stroke-dasharray="3 3" stroke-opacity="0.7"\`;`;
  const after = `: \` stroke-dasharray="3 3"\`;`;
  if (!cardSrc.includes(before)) throw new Error("perturbation anchor not found");
  cardSrc = cardSrc.replace(before, after);
}

const swap0 = readSwapins();
// Populate upper & lower zone temperatures alongside dhw_temp_lo/hi
const states = planStates(plan);
states[DEFAULT_SPACE].attributes.forecast = states[DEFAULT_SPACE].attributes.forecast.map((p, i) => ({
  ...p,
  upper: Number(p.room) + 1.0 + 0.1 * Math.sin(i / 6),
  lower: Number(p.room) - 1.0 - 0.1 * Math.cos(i / 6),
}));

const browser = await chromium.launch();
try {
  let below3 = 0;
  let primaryBelow3 = 0;
  let minRatio = 99;
  let secondaryCount = 0;

  for (const [theme, dark] of [["light", false], ["dark", true]]) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
    await page.addScriptTag({ content: cardSrc });
    const rows = await page.evaluate(({ vars, states, dark }) => {
      const s = document.createElement("style");
      s.textContent = `*,*::before,*::after{box-sizing:border-box} html{${vars}} body{margin:0;padding:8px;background:var(--primary-background-color)} ha-card{display:block;background:var(--card-background-color)} heatpump-optimizer-card{display:block;width:900px}`;
      document.head.appendChild(s);
      const c = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card" });
      c.hass = { states, language: "en", themes: { darkMode: dark } };
      const rgba = (x) => { const m = x.match(/rgba?\(([^)]+)\)/); if (!m) return [0,0,0,0]; const a = m[1].replace(/\//g," ").trim().split(/[\s,]+/).map(Number); return [a[0],a[1],a[2],a.length>=4?a[3]:1]; };
      const over = (fg, bg) => { const a = fg[3]; return [fg[0]*a+bg[0]*(1-a), fg[1]*a+bg[1]*(1-a), fg[2]*a+bg[2]*(1-a), 1]; };
      const lum = ([r,g,b]) => [r,g,b].map(v=>{v/=255;return v<=0.03928?v/12.92:((v+0.055)/1.055)**2.4;}).reduce((acc,v,i)=>acc+v*[0.2126,0.7152,0.0722][i],0);
      const rat = (a,b) => { const [l1,l2]=[lum(a),lum(b)].sort((x,y)=>y-x); return +((l1+0.05)/(l2+0.05)).toFixed(2); };
      const panel = c.shadowRoot.querySelector("rect.panel");
      const bg = over(rgba(getComputedStyle(panel).fill), dark ? [28,28,28,1] : [255,255,255,1]);
      return [...c.shadowRoot.querySelectorAll('path.series[data-key="dhw_temp"], path.series[data-key="house_temp"]')]
        .filter((el) => getComputedStyle(el).stroke !== "none")
        .map((el) => {
          const cs = getComputedStyle(el);
          const c4 = rgba(cs.stroke);
          const so = parseFloat(cs.strokeOpacity);
          const dash = cs.strokeDasharray !== "none";
          const fg = over([c4[0], c4[1], c4[2], c4[3] * (Number.isFinite(so) ? so : 1)], bg);
          return { key: el.dataset.key, dash, so, ratio: rat(fg, bg) };
        });
    }, { vars: THEMES[theme], states, dark });
    for (const r of rows) {
      console.log(`  ${theme} ${r.key} dash=${r.dash} so=${r.so} ratio=${r.ratio}:1`);
      if (r.dash) {
        secondaryCount += 1;
        minRatio = Math.min(minRatio, r.ratio);
        if (r.ratio < 3.0) below3 += 1;
      } else if (r.ratio < 3.0) {
        primaryBelow3 += 1;
      }
    }
    await ctx.close();
  }

  console.log(`RESULT perturbed=${PERTURB ? 1 : 0} flag`);
  console.log(`RESULT secondary_lines_measured=${secondaryCount} count`);
  console.log(`RESULT below_3_count=${below3} count`);
  console.log(`RESULT min_ratio=${minRatio} ratio`);
  console.log(`RESULT null_control_primary_below_3=${primaryBelow3} count`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
} finally {
  await browser.close();
  if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
}
