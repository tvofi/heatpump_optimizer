// D4.M3 theme-mismatch & unthemed contrast audit (what-if semantic text and chart SVG marks).
// Metric: count of active text/mark elements below WCAG 2.2 AA (4.5:1 text, 3:1 marks/large) and minimum contrast ratio across theme/darkMode mismatches and unthemed fallbacks.
// Run: HPO_PLANDATA=<path> node dev/audit/rounds/round13/D4/s3-twin/m3_theme_contrast.mjs
// Expected: whatif_fail_count=4, whatif_min_ratio=2.39; chart_fail_count=11, chart_plate_mismatch_count=3, chart_min_ratio=1.06; perturbed counts=0 (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 headless Chromium).
// Perturbation: built-in perturbed arm swaps dialog semantic text onto paired surface-2/ink-paired tokens and chart SVG HA-var attributes onto --hpo-ink / --hpo-ink-2 / --hpo-plot; both fail counts drop to 0.
// Note: runs from repository root; writes nothing unless --out is passed.

import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  DEFAULT_SPACE, DEFAULT_DHW, HOUR,
  planStates,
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

const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};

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

async function measureArm(browser, { label, css, darkMode, perturb }) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: darkMode ? "dark" : "light" });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  await page.route("http://hpo.local/", (route) =>
    route.fulfill({ status: 200, contentType: "text/html; charset=utf-8", body: "<!doctype html><html><head></head><body></body></html>" })
  );
  await page.goto("http://hpo.local/");
  await page.evaluate(([themeCss, dark]) => {
    const fallbackBg = dark ? "#1c1c1c" : "#ffffff";
    const s = document.createElement("style");
    s.textContent = (themeCss ? `html{${themeCss}} ` : "") +
      `body{margin:0;padding:12px;background:var(--card-background-color,${fallbackBg});font-family:"Liberation Sans",Arial,sans-serif}` +
      `ha-card{display:block;background:var(--card-background-color,${fallbackBg})}` +
      `heatpump-optimizer-card{display:block;width:100%}`;
    document.head.appendChild(s);
  }, [css, darkMode]);
  await page.addScriptTag({ path: CARD_SRC });

  const out = await page.evaluate(async ({ label, darkMode, perturb, basePlan, DEFAULT_SPACE, DEFAULT_DHW, HOUR }) => {
    const clone = (x) => JSON.parse(JSON.stringify(x));
    const wf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const rgba = (s) => (String(s || "").match(/[\d.]+/g) || []).map(Number);
    const lum = ([r, g, b]) => [r, g, b].map((v) => {
      v /= 255;
      return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
    }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
    const ratio = (fg, bg) => {
      const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a);
      return Math.round(((l1 + 0.05) / (l2 + 0.05)) * 100) / 100;
    };
    const bgOf = (el) => {
      for (let e = el; e; e = e.parentElement || (e.getRootNode() && e.getRootNode().host)) {
        if (e.nodeType !== 1) continue;
        const c = rgba(getComputedStyle(e).backgroundColor);
        if (c.length === 3 || (c.length === 4 && c[3] >= 0.999)) return c.slice(0, 3);
      }
      return darkMode ? [28, 28, 28] : [255, 255, 255];
    };
    const mount = (states, cfg = {}, extra = {}) => {
      localStorage.clear();
      document.querySelectorAll("heatpump-optimizer-card").forEach((e) => e.remove());
      const el = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(el);
      el.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
      el.hass = { states, language: "en", themes: { darkMode }, ...extra };
      return el;
    };

    const whatifFails = [];
    const chartFails = [];
    const applyWhatifPerturb = (card) => {
      if (!perturb) return;
      const st = document.createElement("style");
      // Pair semantic text with a matching darkMode surface (--hpo-surface-2 / --hpo-*-bg).
      st.textContent = `
        .whatif .wi-result.cheaper, .whatif .cheaper { color: var(--hpo-ok); background: var(--hpo-ok-bg); padding: 1px 4px; border-radius: 4px; }
        .whatif .wi-result.dearer, .whatif .dearer { color: var(--hpo-crit); background: var(--hpo-crit-bg); padding: 1px 4px; border-radius: 4px; }
        .whatif .wi-hint.wi-warn { color: var(--hpo-warn); background: var(--hpo-warn-bg); padding: 1px 4px; border-radius: 4px; }
      `;
      card.shadowRoot.appendChild(st);
    };
    const applyChartPerturb = (card) => {
      if (!perturb) return;
      const svg = card.shadowRoot.querySelector("dialog[open] .chartwrap svg");
      if (!svg) return;
      for (const el of svg.querySelectorAll("text, line, rect.lane-label-plate")) {
        const f = el.getAttribute("fill") || "";
        const s = el.getAttribute("stroke") || "";
        if (f.includes("--secondary-text-color")) el.setAttribute("fill", "var(--hpo-ink-2, #727272)");
        if (f.includes("--primary-text-color")) el.setAttribute("fill", "var(--hpo-ink, #212121)");
        if (f.includes("--card-background-color")) el.setAttribute("fill", "var(--hpo-plot, #ffffff)");
        if (s.includes("--primary-text-color")) el.setAttribute("stroke", "var(--hpo-ink, #212121)");
        if (s.includes("--secondary-text-color")) el.setAttribute("stroke", "var(--hpo-ink-2, #727272)");
      }
    };

    // 1. Real .dearer error state: save failure + day-empty warning (extra_save_fail)
    const sched = clone(basePlan);
    sched[DEFAULT_SPACE].attributes.day_start_hour = 7;
    sched[DEFAULT_SPACE].attributes.day_end_hour = 22;
    sched[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
    const cSave = mount(sched, { what_if: true }, { callService: async () => { throw new Error("save failed"); } });
    cSave._onCardClick({});
    await wf();
    const end = cSave.shadowRoot.querySelector(".wi-day-end");
    if (end) { end.value = ""; end.dispatchEvent(new Event("change", { bubbles: true })); }
    const save = cSave.shadowRoot.querySelector(".wi-save");
    if (save) { save.click(); save.click(); }
    await new Promise((r) => setTimeout(r, 25));
    await wf();
    applyWhatifPerturb(cSave);
    await wf();
    for (const sel of [".wi-result.dearer", ".wi-hint.wi-warn.wi-day-empty"]) {
      const el = cSave.shadowRoot.querySelector(sel);
      if (!el || !el.getClientRects().length) continue;
      const cs = getComputedStyle(el);
      const fg = rgba(cs.color).slice(0, 3);
      const bg = bgOf(el);
      const r = ratio(fg, bg);
      if (r < 4.5) whatifFails.push({ state: "save_fail+day_empty", sel, r, fg: cs.color, bg: `rgb(${bg.join(",")})`, txt: el.textContent.trim().slice(0, 40) });
    }

    // 2. Real .dearer pin failure (extra_pin_fail)
    const cPin = mount(clone(basePlan), { what_if: true }, { callService: async () => { throw new Error("boom"); } });
    cPin._onCardClick({});
    await wf();
    const runs = cPin.manual.draft().dhw;
    const [lo] = cPin.manual.bounds();
    const idx = runs.findIndex((r) => r.end > lo && r.start >= lo);
    const svgP = cPin.shadowRoot.querySelector("dialog[open] .chartwrap svg");
    const geom = cPin._geom;
    if (idx >= 0 && svgP && geom) {
      const sr = svgP.getBoundingClientRect();
      const vb = svgP.viewBox.baseVal;
      const xToClient = (t) => sr.left + (geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW) / vb.width * sr.width;
      const tgt = svgP.querySelector(`.slot-hit[data-channel="dhw"][data-index="${idx}"]`) || svgP;
      tgt.dispatchEvent(new PointerEvent("pointerdown", { clientX: xToClient(runs[idx].start + 60000), clientY: sr.top + 40, bubbles: true }));
      window.dispatchEvent(new PointerEvent("pointermove", { clientX: xToClient(runs[idx].start + 60000 + HOUR), clientY: sr.top + 40, bubbles: true }));
      window.dispatchEvent(new PointerEvent("pointerup", { bubbles: true }));
    }
    const pin = cPin.shadowRoot.querySelector(".wi-pin");
    if (pin) pin.click();
    await new Promise((r) => setTimeout(r, 25));
    await wf();
    applyWhatifPerturb(cPin);
    await wf();
    for (const sel of [".wi-pin-result .dearer", ".wi-delta .delta.dearer"]) {
      const el = cPin.shadowRoot.querySelector(sel);
      if (!el || !el.getClientRects().length) continue;
      const cs = getComputedStyle(el);
      const fg = rgba(cs.color).slice(0, 3);
      const bg = bgOf(el);
      const r = ratio(fg, bg);
      if (r < 4.5) whatifFails.push({ state: "pin_fail", sel, r, fg: cs.color, bg: `rgb(${bg.join(",")})`, txt: el.textContent.trim().slice(0, 40) });
    }

    // 3. Real chart SVG marks (timeAxis, valueAxis ticks/unit, lane-label, lane-more, .now line)
    const cCh = mount(clone(basePlan));
    cCh._onCardClick({});
    cCh.view.zoom(0.25);
    await wf();
    applyChartPerturb(cCh);
    const svgC = cCh.shadowRoot.querySelector("dialog[open] .chartwrap svg");
    const panel = svgC && svgC.querySelector("rect.panel");
    const plotBg = panel ? rgba(getComputedStyle(panel).fill).slice(0, 3) : (darkMode ? [28, 28, 28] : [255, 255, 255]);
    const sample = (svgEl, stateTag, sel, kind, need) => {
      const el = svgEl && svgEl.querySelector(sel);
      if (!el) return;
      const cs = getComputedStyle(el);
      const prop = kind === "line" ? "stroke" : "fill";
      const fg = rgba(cs[prop]).slice(0, 3);
      let bg = plotBg;
      if (sel === "text.lane-label") {
        const plate = svgEl.querySelector("rect.lane-label-plate");
        if (plate) bg = rgba(getComputedStyle(plate).fill).slice(0, 3);
      }
      const r = ratio(fg, bg);
      if (r < need) chartFails.push({ state: stateTag, sel, prop, r, need, fg: cs[prop], bg: `rgb(${bg.join(",")})`, txt: (el.textContent || "").trim().slice(0, 20) });
    };
    const axisTexts = [...(svgC ? svgC.querySelectorAll("text") : [])].filter((t) => !t.classList.length);
    if (axisTexts.length) {
      const cs = getComputedStyle(axisTexts[0]);
      const fg = rgba(cs.fill).slice(0, 3);
      const r = ratio(fg, plotBg);
      if (r < 4.5) chartFails.push({ state: "expanded_zoomed", sel: "text(axis)", prop: "fill", r, need: 4.5, fg: cs.fill, bg: `rgb(${plotBg.join(",")})`, txt: axisTexts[0].textContent.trim() });
    }
    sample(svgC, "expanded_zoomed", "text.lane-label", "text", 4.5);
    sample(svgC, "expanded_zoomed", "text.lane-more", "text", 3.0);
    const plate = svgC && svgC.querySelector("rect.lane-label-plate");
    if (plate) {
      const pBg = rgba(getComputedStyle(plate).fill).slice(0, 3);
      const pCr = ratio(pBg, plotBg);
      if (pCr > 1.5) chartFails.push({ state: "expanded_zoomed", sel: "rect.lane-label-plate", prop: "fill_vs_plot", r: pCr, need: 1.0, fg: getComputedStyle(plate).fill, bg: `rgb(${plotBg.join(",")})`, txt: "plate!=plot" });
    }
    const cPlan = mount(clone(basePlan));
    cPlan._onCardClick({});
    await wf();
    applyChartPerturb(cPlan);
    sample(cPlan.shadowRoot.querySelector("dialog[open] .chartwrap svg"), "expanded_plan", "line.now", "line", 3.0);

    return { label, perturb, whatifFails, chartFails };
  }, { label, darkMode, perturb, basePlan, DEFAULT_SPACE, DEFAULT_DHW, HOUR });

  await ctx.close();
  return out;
}

const browser = await launchBrowser();
const ARMS = [
  { label: "dark_vars_darkMode_false", css: THEMES.dark, darkMode: false },
  { label: "light_vars_darkMode_true", css: THEMES.light, darkMode: true },
  { label: "unthemed_light", css: "", darkMode: false },
  { label: "unthemed_dark", css: "", darkMode: true },
];
const report = { baseline_sha: "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", baseline: [], perturbed: [] };
try {
  for (const a of ARMS) report.baseline.push(await measureArm(browser, { ...a, perturb: false }));
  for (const a of ARMS) report.perturbed.push(await measureArm(browser, { ...a, perturb: true }));
} finally {
  await browser.close();
}

const summarize = (runs) => {
  const wf = runs.flatMap((x) => x.whatifFails.map((f) => ({ arm: x.label, ...f })));
  const ch = runs.flatMap((x) => x.chartFails.map((f) => ({ arm: x.label, ...f })));
  const chContrast = ch.filter((f) => f.prop !== "fill_vs_plot");
  return {
    wfCount: wf.length,
    wfMin: wf.length ? Math.min(...wf.map((f) => f.r)) : null,
    chCount: chContrast.length,
    chPlateMismatch: ch.filter((f) => f.prop === "fill_vs_plot").length,
    chMin: chContrast.length ? Math.min(...chContrast.map((f) => f.r)) : null,
    wf,
    ch,
  };
};

const b = summarize(report.baseline);
const p = summarize(report.perturbed);
if (outPath) writeFileSync(outPath, JSON.stringify({ ...report, summary: { baseline: b, perturbed: p } }, null, 2));

console.log(`RESULT whatif_fail_count=${b.wfCount} count`);
console.log(`RESULT whatif_min_ratio=${b.wfMin ?? "pass"} ratio`);
console.log(`RESULT whatif_perturbed_fail_count=${p.wfCount} count`);
console.log(`RESULT chart_fail_count=${b.chCount} count`);
console.log(`RESULT chart_plate_mismatch_count=${b.chPlateMismatch} count`);
console.log(`RESULT chart_min_ratio=${b.chMin ?? "pass"} ratio`);
console.log(`RESULT chart_perturbed_fail_count=${p.chCount} count`);
console.log(`RESULT chart_perturbed_plate_mismatch_count=${p.chPlateMismatch} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`);
console.log(`RESULT thread_factor=1.00 ratio`);
console.log(`RESULT swapins=${readSwapins()} count`);
for (const f of b.wf) console.log(`  WF_FAIL ${f.arm} ${f.state} ${f.sel} r=${f.r} fg=${f.fg} bg=${f.bg} txt=${JSON.stringify(f.txt)}`);
for (const f of b.ch) console.log(`  CH_FAIL ${f.arm} ${f.state} ${f.sel} ${f.prop} r=${f.r} need=${f.need} fg=${f.fg} bg=${f.bg}`);
