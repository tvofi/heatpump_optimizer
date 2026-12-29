// R13-NZONE-P6b Playwright rendered preview harness.
//
// Renders the shipped custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
// in headless Chromium across:
//   - themes: light, dark
//   - viewports: desktop (1280x800), mobile (375x812)
//   - layouts: 1-room (Shadow E7), 4-room (all 4 states + bypass), 32-room (full stress),
//              and Plan tab with stepped ceiling overlay picked
//
// Usage:
//   NODE_PATH=<playwright node_modules> node dev/audit/harnesses/r13_nzone_p6b_preview.mjs
//
// Env overrides:
//   HPO_PLANDATA     path to tests/plan_view.py JSON payload
//   HPO_PREVIEW_OUT  output directory for PNG screenshots (default: /tmp/r13-p6b-preview)

import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(__dirname, "../../..");
const testsDir = path.join(repo, "tests");
const cardSrc = readFileSync(
  path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"),
  "utf8"
);

const { DEFAULT_SPACE, planStates } = await import(
  path.join(testsDir, "card_rig.mjs")
);

const defaultPlan = path.join(
  "/tmp",
  `plandata-${createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
const planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  console.error(`FAIL: plan payload ${planPath} not found -- run tests/plan_view.py first`);
  process.exit(1);
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const outDir = process.env.HPO_PREVIEW_OUT || "/tmp/r13-p6b-preview";
mkdirSync(outDir, { recursive: true });

const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};

const VIEWPORTS = [
  { name: "desktop", width: 1280, height: 800 },
  { name: "mobile", width: 375, height: 812 },
];

const REASONS = [
  "not_selected", "unsuitable", "short_history", "collinear", "minimum_flow",
  "no_flow_share", "pump_not_driven", "no_gain", "throttled_valve", "cooling",
  "multi_room_group", "monitor_only", "silent", "off",
];

function ceilingSchedule(baseIso, baseC) {
  const start = Date.parse(baseIso);
  return Array.from({ length: 12 }, (_, i) => ({
    t: new Date(start + i * 3600 * 1000).toISOString(),
    v: Number((baseC + (i % 4 === 2 ? 1.0 : i % 3 === 0 ? 0.5 : 0.0)).toFixed(1)),
  }));
}

function makeZones(count, baseIso) {
  const until = new Date(Date.parse(baseIso) + 5 * 3600 * 1000).toISOString();
  if (count === 1) {
    return [{
      group_id: "living",
      label: "Living room",
      temp_c: 21.1,
      bypasses_valve: false,
      control: {
        state: "watching",
        mode: "shadow",
        reason: "no_gain",
        days: 4,
        window_days: 10,
        required_days: 7,
        wanted_c: 21.0,
        ceiling_c: 21.5,
        command_c: 21.5,
        ceiling_schedule: ceilingSchedule(baseIso, 21.5),
      },
    }];
  }
  if (count === 4) {
    return [
      {
        group_id: "living", label: "Living room", temp_c: 21.1, bypasses_valve: true,
        control: { state: "planned", mode: "live", wanted_c: 21.0, ceiling_c: 21.5, command_c: 21.5, ceiling_schedule: ceilingSchedule(baseIso, 21.5) },
      },
      {
        group_id: "kitchen", label: "Kitchen", temp_c: 20.6, bypasses_valve: false,
        control: { state: "watching", mode: "shadow", reason: "no_gain", days: 3, window_days: 10, wanted_c: 20.5, ceiling_c: 21.0, ceiling_schedule: ceilingSchedule(baseIso, 21.0) },
      },
      {
        group_id: "bedroom", label: "Master bedroom", temp_c: 19.4, bypasses_valve: false,
        control: { state: "person", mode: "live", wanted_c: 22.0, command_c: 22.0, person_until: until },
      },
      {
        group_id: "bath", label: "Bath upstairs", temp_c: 21.8, bypasses_valve: false,
        control: { state: "paused", mode: "monitor_only", reason: "silent", wanted_c: 22.0 },
      },
    ];
  }
  const states = ["watching", "planned", "person", "paused"];
  return Array.from({ length: count }, (_, i) => {
    const st = states[i % states.length];
    const reason = REASONS[i % REASONS.length];
    const base = 19.0 + (i % 5) * 0.5;
    return {
      group_id: `room_${i + 1}`,
      label: `Room ${i + 1}`,
      temp_c: Number((base + 0.2).toFixed(1)),
      bypasses_valve: i % 9 === 0,
      control: {
        state: st,
        mode: st === "watching" ? "shadow" : (reason === "monitor_only" ? "monitor_only" : "live"),
        reason: st === "watching" || st === "paused" ? reason : undefined,
        days: st === "watching" ? (i % 10) : undefined,
        window_days: 10,
        wanted_c: base,
        ceiling_c: st === "planned" ? base + 0.5 : undefined,
        command_c: st === "person" ? base + 1.0 : base + 0.5,
        person_until: st === "person" ? until : undefined,
        ceiling_schedule: i === 0 ? ceilingSchedule(baseIso, base + 0.5) : undefined,
      },
    };
  });
}

function buildHtml(themeName) {
  const bg = themeName === "dark" ? "#111111" : "#fafafa";
  return `<!doctype html><html><head><meta charset="utf-8">
    <style>:root{${THEMES[themeName]}}html,body{margin:0;padding:8px;background:${bg};font-family:Roboto,Arial,sans-serif;}</style>
    </head><body><div id="host"></div></body></html>`;
}

async function launchBrowser() {
  const candidates = [
    process.env.CHROME_PATH,
    chromium.executablePath(),
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  const found = candidates.find((p) => existsSync(p));
  return chromium.launch(found ? { headless: true, executablePath: found } : { headless: true });
}

async function main() {
  const browser = await launchBrowser();
  const results = [];
  let fails = 0;
  const baseIso = plan.space_plan.forecast[0].t;

  try {
    for (const theme of ["light", "dark"]) {
      for (const vp of VIEWPORTS) {
        for (const scenario of [
          { name: "1room", count: 1, page: "health", pickChart: false },
          { name: "4room", count: 4, page: "health", pickChart: false },
          { name: "32room", count: 32, page: "health", pickChart: false },
          { name: "1room-plan-ceiling", count: 1, page: "plan", pickChart: true },
        ]) {
          const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height } });
          const page = await context.newPage();
          const errors = [];
          page.on("pageerror", (e) => errors.push(String(e)));
          page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });

          await page.setContent(buildHtml(theme));
          await page.addScriptTag({ content: cardSrc });

          const st = planStates(plan);
          st[DEFAULT_SPACE].attributes.zones = makeZones(scenario.count, baseIso);

          const metrics = await page.evaluate(({ states, dark, pageName, pickChart }) => {
            const el = document.createElement("heatpump-optimizer-card");
            el.setConfig({ type: "custom:heatpump-optimizer-card" });
            el.hass = { states, language: "en", themes: { darkMode: dark } };
            document.getElementById("host").appendChild(el);
            el._onCardClick({});
            if (pickChart) el._pickedZone = "living";
            el.dialog.page = pageName;
            el._render();

            const parseRgb = (s) => {
              const m = s.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([0-9.]+))?\)/);
              return m ? [Number(m[1]), Number(m[2]), Number(m[3]), m[4] === undefined ? 1 : Number(m[4])] : null;
            };
            const lum = ([r, g, b]) => {
              const c = [r, g, b].map((v) => {
                const s = v / 255;
                return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
              });
              return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
            };
            const ratio = (a, b) => {
              const la = lum(a), lb = lum(b);
              return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
            };
            const effBg = (node) => {
              let cur = node;
              while (cur && cur.nodeType === 1) {
                const c = parseRgb(getComputedStyle(cur).backgroundColor);
                if (c && c[3] > 0.85) return c;
                cur = cur.parentElement || (cur.getRootNode && cur.getRootNode().host);
              }
              return [255, 255, 255, 1];
            };

            const sr = el.shadowRoot;
            const dlg = sr.querySelector("dialog.expanded");
            const cards = [...sr.querySelectorAll(".zc-card")];
            const ceilingPaths = dlg ? dlg.querySelectorAll("path.zone-ceiling").length : 0;
            let minContrast = 99;
            let worstSel = "";
            for (const sel of [".zc-name", ".zc-detail", ".zc-temps", ".zc-tag", ".zone-control .status-pill"]) {
              for (const node of sr.querySelectorAll(sel)) {
                const fg = parseRgb(getComputedStyle(node).color);
                const bg = effBg(node);
                if (fg && bg) {
                  const r = ratio(fg, bg);
                  if (r < minContrast) { minContrast = r; worstSel = `${sel}:${node.textContent.slice(0, 20)}`; }
                }
              }
            }
            const overflow = dlg ? dlg.scrollWidth - dlg.clientWidth : 0;
            const body = sr.querySelector(".dlg-body");
            const chartWrap = dlg ? dlg.querySelector(".chartwrap") : null;
            const bodyOverflow = pageName === "health"
              ? (body ? body.scrollWidth - body.clientWidth : 0)
              : (chartWrap ? chartWrap.scrollWidth - chartWrap.clientWidth : 0);
            return {
              cardCount: cards.length,
              ceilingPaths,
              overflow,
              bodyOverflow,
              minContrast: Number(minContrast.toFixed(2)),
              worstSel,
            };
          }, { states: st, dark: theme === "dark", pageName: scenario.page, pickChart: scenario.pickChart });

          const file = `${scenario.name}-${vp.name}-${theme}.png`;
          await page.screenshot({ path: path.join(outDir, file), fullPage: false });
          await context.close();

          const okCount = scenario.page === "health" ? metrics.cardCount === scenario.count : metrics.ceilingPaths === 1;
          const okOverflow = metrics.overflow <= 1 && metrics.bodyOverflow <= 1;
          const okContrast = scenario.page === "plan" || metrics.minContrast >= 4.5;
          const ok = errors.length === 0 && okCount && okOverflow && okContrast;
          if (!ok) fails += 1;
          results.push({ file, ok, errors, ...metrics });
          console.log(`${ok ? "ok  " : "FAIL"} ${file} cards=${metrics.cardCount} ceiling=${metrics.ceilingPaths} overflow=${metrics.overflow}/${metrics.bodyOverflow} minContrast=${metrics.minContrast} (${metrics.worstSel}) errs=${errors.length}`);
        }
      }
    }
  } finally {
    await browser.close();
  }

  console.log(`\nPreview screenshots written to ${outDir} (${results.length} renders, ${fails} failed)`);
  if (fails > 0) process.exit(1);
}

main();
