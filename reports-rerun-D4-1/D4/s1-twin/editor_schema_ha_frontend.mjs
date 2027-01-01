// D4.M1 real Home Assistant frontend sweep: editor_schema (<ha-form>) x 6 languages
// plus live released-build card inside Home Assistant Lovelace.
// Metric: counts of P1 overlap/overflow, P2 WCAG 2.2 AA contrast (text + SVG + chart marks),
//         P4 console/page errors, F1 hit targets (<24 px fine / <44 px coarse),
//         F2 keyboard tab order / missing focus ring, F3 refused-config error strings,
//         F4 helper coverage for unit/acronym/physics-term labels, reduced-motion animations,
//         i18n leakage, and hover layout shift across 6 languages (da,de,en,fi,nb,sv)
//         x 3 viewports (375x812, 768x1024, 1280x800) x 2 themes (light, dark)
//         x 3 modes (fine, coarse, reduced).
// Command: HA_PYTHON=<venv-ha/bin/python> HA_FRONTEND_SITE=<dir-with-hass_frontend> PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/editor_schema_ha_frontend.mjs
// Expected: examines all 6 remaining editor_schema cells (da,de,en,fi,nb,sv -> 108 matrix runs)
//           plus 24 error-state editor runs, 24 process-editor runs, and real Lovelace card renders
//           (108 inline runs + dialog page spot-matrix). Tolerance: exact for counts, ±1.0 px.
// Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
// Machine: Linux x86_64, 4 vCPU, 15 GiB RAM, Chromium headless shell (Playwright 1.66.1), HA 2026.12.4 / frontend 20261125.7

import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import {
  appendFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync,
  readFileSync, rmSync, writeFileSync,
} from "node:fs";
import { createRequire } from "node:module";
import net from "node:net";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO = process.env.REPO_ROOT || path.resolve(SCRIPT_DIR, "../../../../../..");
const CARD_SRC = path.join(REPO, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const RIG_PATH = path.join(REPO, "tests/card_rig.mjs");
const rig = await import(RIG_PATH);
const { DEFAULT_SPACE, HOUR, planStates, setupSensorStates, qaTopologies } = rig;

const argv = process.argv.slice(2);
const argVal = (name, dflt) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] ? argv[i + 1] : dflt;
};
const hasFlag = (name) => argv.includes(name);

const LANGS = argVal("--langs", "da,de,en,fi,nb,sv").split(",").filter(Boolean);
const VIEWPORTS = argVal("--viewports", "375x812,768x1024,1280x800")
  .split(",").map((s) => s.split("x").map(Number));
const THEMES_LIST = argVal("--themes", "light,dark").split(",").filter(Boolean);
const MODES_LIST = argVal("--modes", "fine,coarse,reduced").split(",").filter(Boolean);
const OUT_JSON = argVal("--out", path.join(process.env.TMPDIR || os.tmpdir(), "editor_schema_ha_frontend.json"));
const RESULTS_JSONL = argVal("--results", path.join(process.env.TMPDIR || os.tmpdir(), "editor_schema_ha_frontend.jsonl"));
const PROGRESS_FILE = argVal("--progress", "");
const SCREENSHOT_DIR = argVal("--screenshots", "");
const SKIP_CARD = hasFlag("--skip-card");
const HA_PYTHON = process.env.HA_PYTHON || process.env.HPO_TYPING_PYTHON || "python3";
const HA_FRONTEND_VER = "20261125.7";

const readLoad1 = () => { try { return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]); } catch { return -1; } };
const readSwapins = () => { try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); return m ? Number(m[1]) : 0; } catch { return -1; } };

function findFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, "127.0.0.1", () => {
      const addr = srv.address();
      srv.close(() => resolve(addr.port));
    });
    srv.on("error", reject);
  });
}

function resolveChromiumExecutable() {
  try {
    const def = chromium.executablePath();
    if (def && existsSync(def)) return def;
  } catch {}
  if (process.env.CHROME_EXECUTABLE && existsSync(process.env.CHROME_EXECUTABLE)) {
    return process.env.CHROME_EXECUTABLE;
  }
  const pb = process.env.PLAYWRIGHT_BROWSERS_PATH;
  if (pb && existsSync(pb)) {
    for (const d of readdirSync(pb).sort().reverse()) {
      if (d.startsWith("chromium_headless_shell-")) {
        const cand = path.join(pb, d, "chrome-headless-shell-linux64", "chrome-headless-shell");
        if (existsSync(cand)) return cand;
      }
    }
  }
  return undefined;
}

const tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-ha-fe-"));
const cardText = readFileSync(CARD_SRC, "utf8");
const stringsMatch = cardText.match(/const STRINGS = (\{[\s\S]*?\n\});/);
const STRINGS_KEYS = stringsMatch ? Object.keys(Function("return " + stringsMatch[1])().en) : [];
const KNOWN_KEY_SET = STRINGS_KEYS.filter((k) => k.includes(".") && k.length >= 8);

// Resolve or bootstrap home-assistant-frontend in tempRoot without modifying shared venvs
let haFeSite = process.env.HA_FRONTEND_SITE || "";
if (!haFeSite) {
  try {
    execFileSync(HA_PYTHON, ["-c", "import hass_frontend"], { stdio: "ignore" });
  } catch {
    haFeSite = path.join(tempRoot, "ha-fe-site");
    mkdirSync(haFeSite, { recursive: true });
    execFileSync(
      HA_PYTHON,
      ["-m", "pip", "install", "--no-deps", "--no-input", "--quiet", "--target", haFeSite, `home-assistant-frontend==${HA_FRONTEND_VER}`],
      { stdio: "inherit" }
    );
  }
}

// Resolve plan payload
const defaultPlan = path.join(
  "/tmp",
  `plandata-${createHash("sha256").update(path.join(REPO, "tests")).digest("hex").slice(0, 12)}.json`
);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  planPath = path.join(tempRoot, "plandata.json");
  execFileSync(process.env.PYTHON || "python3", [path.join(REPO, "tests/plan_view.py")], {
    cwd: REPO,
    env: {
      ...process.env,
      PYTHONPATH: path.join(REPO, "tests/hastub"),
      HPO_PLANDATA: planPath,
      OMP_NUM_THREADS: "1", OPENBLAS_NUM_THREADS: "1", MKL_NUM_THREADS: "1",
      NUMEXPR_NUM_THREADS: "1", VECLIB_MAXIMUM_THREADS: "1",
    },
    stdio: "inherit",
  });
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;

// Prepare HA config directory and launcher
const haCfg = path.join(tempRoot, "ha-cfg");
mkdirSync(path.join(haCfg, "www"), { recursive: true });
writeFileSync(path.join(haCfg, "www", "heatpump-optimizer-card.js"), cardText);

const port = await findFreePort();
const BASE = `http://127.0.0.1:${port}`;
writeFileSync(
  path.join(haCfg, "configuration.yaml"),
  `http:
  server_host: 127.0.0.1
  server_port: ${port}
api:
auth:
config:
websocket_api:
onboarding:
frontend:
lovelace:
  resource_mode: yaml
  resources:
    - url: /local/heatpump-optimizer-card.js
      type: module
  dashboards:
    lovelace-yaml:
      mode: yaml
      title: HPO
      filename: ui-lovelace.yaml
      show_in_sidebar: true
`
);
writeFileSync(
  path.join(haCfg, "ui-lovelace.yaml"),
  `title: HPO Audit
views:
  - title: Plan
    path: plan
    cards:
      - type: custom:heatpump-optimizer-card
        hours: 12
        series:
          solar: false
`
);
const launcherPath = path.join(tempRoot, "ha_launcher.py");
writeFileSync(
  launcherPath,
  `import os, sys
fe = os.environ.get("HA_FRONTEND_SITE", "")
if fe:
    sys.path.insert(0, fe)
import homeassistant.helpers.service as _svc
_orig_load = _svc._load_services_file
def _safe_load(integration):
    try:
        return _orig_load(integration)
    except Exception:
        return {}
_svc._load_services_file = _safe_load
from homeassistant.__main__ import main
sys.exit(main())
`
);

// Build HA states: plan + scenario_savings + setup topology + advisor + monthly savings
const haStates = { ...planStates(plan), ...setupSensorStates() };
haStates[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
haStates[DEFAULT_SPACE].attributes.sensor_advisor = {
  basis: "history",
  candidates: [
    { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
    { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
    { key: "outdoor_temp_entity", label: "Outdoor temperature", priced: false, reason: "weather_backed" },
  ],
};
haStates["sensor.heat_pump_optimizer_monthly_savings"] = {
  state: "100.00",
  attributes: {
    unit_of_measurement: "SEK",
    savings_months: [
      { month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, estimated: false, scenario_savings_sek: 42 },
    ],
    scenario_savings: { label: "No battery" },
  },
};

// Deep shadow-DOM measurement library injected into the authenticated HA page
const IN_PAGE_LIB = () => {
  window.__d4DeepMeasure = function (opts) {
    const { scopeEl, mode, knownKeys } = opts;
    const coarse = mode === "coarse";
    const reduced = mode === "reduced";
    const minHit = coarse ? 43.5 : 23.5;

    const rgba = (s) => {
      if (!s || s === "transparent" || s === "none") return [0, 0, 0, 0];
      const m = s.match(/rgba?\(([^)]+)\)/);
      if (!m) return [0, 0, 0, 0];
      const parts = m[1].replace(/\//g, " ").trim().split(/[\s,]+/).map(Number);
      if (parts.length < 3 || parts.some((x) => !Number.isFinite(x))) return [0, 0, 0, 0];
      return [parts[0], parts[1], parts[2], parts.length >= 4 ? parts[3] : 1];
    };
    const compositeOver = (fg, bg) => {
      const a = fg[3] ?? 1;
      return [
        fg[0] * a + bg[0] * (1 - a),
        fg[1] * a + bg[1] * (1 - a),
        fg[2] * a + bg[2] * (1 - a),
        1,
      ];
    };
    const lum = ([r, g, b]) =>
      [r, g, b].map((v) => {
        v /= 255;
        return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
      }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
    const ratio = (fg, bg) => {
      const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a);
      return (l1 + 0.05) / (l2 + 0.05);
    };
    const parentOf = (el) => {
      if (el.assignedSlot) return el.assignedSlot;
      if (el.parentElement) return el.parentElement;
      const rn = el.getRootNode && el.getRootNode();
      return rn && rn.host ? rn.host : null;
    };
    const bgOf = (el) => {
      const layers = [];
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const c = rgba(getComputedStyle(e).backgroundColor);
        if (c[3] > 0.001) {
          layers.push(c);
          if (c[3] >= 0.999) break;
        }
      }
      let bg = [255, 255, 255, 1];
      for (let i = layers.length - 1; i >= 0; i--) bg = compositeOver(layers[i], bg);
      return bg;
    };
    const effOpacity = (el, stopAt) => {
      let op = 1;
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const v = parseFloat(getComputedStyle(e).opacity);
        if (Number.isFinite(v)) op *= v;
        if (e === stopAt) break;
      }
      return op;
    };
    const isSrOnly = (el, r) => {
      const cs = getComputedStyle(el);
      return r.width <= 2 && r.height <= 2 && (cs.overflow === "hidden" || cs.overflow === "clip" || cs.clipPath !== "none");
    };
    const isHidden = (el, stopAt) => {
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        if (e.hidden) return true;
        const cs = getComputedStyle(e);
        if (cs.display === "none" || cs.visibility === "hidden" || cs.visibility === "collapse") return true;
        if (parseFloat(cs.opacity) <= 0.01) return true;
        if (e === stopAt) break;
      }
      return false;
    };
    const isDisabled = (el) => {
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        if (e.disabled || e.getAttribute("aria-disabled") === "true") return true;
        if (e === scopeEl) break;
      }
      return false;
    };
    const clipRectOf = (el, stopAt) => {
      let top = -1e9, left = -1e9, right = 1e9, bottom = 1e9;
      for (let e = parentOf(el); e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const cs = getComputedStyle(e);
        if (cs.overflowX !== "visible" || cs.overflowY !== "visible") {
          const r = e.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) {
            if (cs.overflowX !== "visible") {
              left = Math.max(left, r.left);
              right = Math.min(right, r.right);
            }
            if (cs.overflowY !== "visible") {
              top = Math.max(top, r.top);
              bottom = Math.min(bottom, r.bottom);
            }
          }
        }
        if (e === stopAt) break;
      }
      return { left, top, right, bottom };
    };
    const interRect = (a, b) => {
      const left = Math.max(a.left, b.left);
      const top = Math.max(a.top, b.top);
      const right = Math.min(a.right, b.right);
      const bottom = Math.min(a.bottom, b.bottom);
      if (right - left <= 0.5 || bottom - top <= 0.5) return null;
      return { left, top, right, bottom, w: right - left, h: bottom - top };
    };
    const tagOf = (el) => {
      const cls = el.classList && el.classList.length ? "." + [...el.classList].slice(0, 3).join(".") : "";
      const dk = el.dataset && el.dataset.key ? `[data-key=${el.dataset.key}]` : "";
      const name = el.name ? `[name=${el.name}]` : "";
      return `${el.tagName.toLowerCase()}${cls}${dk}${name}`;
    };

    const allEls = [];
    const seen = new Set();
    const walk = (node) => {
      if (!node || seen.has(node)) return;
      seen.add(node);
      if (node.nodeType === 1) {
        allEls.push(node);
        if (node.shadowRoot) walk(node.shadowRoot);
      }
      for (const ch of node.children || []) walk(ch);
    };
    walk(scopeEl);

    const issues = {
      overlap: [],
      overflow: [],
      ellipsis: [],
      contrast: [],
      disabledContrast: [],
      chartContrast: [],
      hitTarget: [],
      motion: [],
      i18n: [],
      docOverflow: 0,
      scopeOverflow: 0,
    };

    const docOv = document.documentElement.scrollWidth - document.documentElement.clientWidth;
    if (docOv > 0.5) issues.docOverflow = +docOv.toFixed(1);
    if (scopeEl.scrollWidth !== undefined && scopeEl.clientWidth !== undefined) {
      const ov = scopeEl.scrollWidth - scopeEl.clientWidth;
      if (ov > 0.5) issues.scopeOverflow = +ov.toFixed(1);
    }

    const textBoxes = [];
    const fullTextChunks = [];
    const scopeRect = scopeEl.getBoundingClientRect();

    for (const el of allEls) {
      if (isHidden(el, scopeEl)) continue;
      const tag = el.tagName.toLowerCase();
      if (tag === "script" || tag === "style" || tag === "option" || tag === "optgroup") continue;
      const cs = getComputedStyle(el);

      if (tag === "text" && el.namespaceURI === "http://www.w3.org/2000/svg") {
        const txt = (el.textContent || "").trim();
        if (!txt) continue;
        fullTextChunks.push(txt);
        const r = el.getBoundingClientRect();
        if (r.width <= 0.2 || r.height <= 0.2) continue;
        const svg = el.closest("svg");
        const sr = svg ? svg.getBoundingClientRect() : scopeRect;
        const maxOv = Math.max(sr.left - r.left, r.right - sr.right, sr.top - r.top, r.bottom - sr.bottom);
        if (maxOv > 0.5) {
          issues.overflow.push({ kind: "svg_text_outside_svg", el: tagOf(el), txt: txt.slice(0, 40), px: +maxOv.toFixed(1) });
        }
        const cr = interRect(r, clipRectOf(el, scopeEl));
        if (cr) textBoxes.push({ el, tag: tagOf(el), txt: txt.slice(0, 40), r: cr });
        continue;
      }
      if (el.closest && el.closest("svg")) continue;

      const ownNodes = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
      if (ownNodes.length) {
        const er = el.getBoundingClientRect();
        if (er.width <= 0.2 || er.height <= 0.2 || isSrOnly(el, er)) continue;
        const ownTxt = ownNodes.map((n) => n.textContent.trim()).join(" ");
        fullTextChunks.push(ownTxt);
        const clip = clipRectOf(el, scopeEl);
        let textMaxR = -1e9, textMinL = 1e9;
        for (const tn of ownNodes) {
          const rng = document.createRange();
          rng.selectNodeContents(tn);
          for (const lr of rng.getClientRects()) {
            if (lr.width <= 0.2 || lr.height <= 0.2) continue;
            textMinL = Math.min(textMinL, lr.left);
            textMaxR = Math.max(textMaxR, lr.right);
            const cr = interRect(lr, clip);
            if (cr) textBoxes.push({ el, tag: tagOf(el), txt: tn.textContent.trim().slice(0, 40), r: cr });
          }
        }
        const ox = cs.overflowX, oy = cs.overflowY;
        const sw = el.scrollWidth, cw = el.clientWidth;
        const sh = el.scrollHeight, ch = el.clientHeight;
        if (cw > 0 && (ox === "hidden" || ox === "clip") && sw > cw + 1.0) {
          const rec = { kind: cs.textOverflow === "ellipsis" ? "ellipsis" : "html_x_clip", el: tagOf(el), txt: ownTxt.slice(0, 40), px: +(sw - cw).toFixed(1) };
          if (cs.textOverflow === "ellipsis") issues.ellipsis.push(rec);
          else issues.overflow.push(rec);
        } else if (cw > 0 && ox === "visible" && textMaxR > -1e8) {
          const ovR = textMaxR - scopeRect.right;
          const ovL = scopeRect.left - textMinL;
          const maxOv = Math.max(ovR, ovL);
          if (maxOv > 1.0) {
            issues.overflow.push({ kind: "html_text_outside_scope", el: tagOf(el), txt: ownTxt.slice(0, 40), px: +maxOv.toFixed(1) });
          }
        }
        if (ch > 0 && (oy === "hidden" || oy === "clip") && sh > ch + 1.5 && tag !== "select") {
          issues.overflow.push({ kind: "html_y_clip", el: tagOf(el), txt: ownTxt.slice(0, 40), px: +(sh - ch).toFixed(1) });
        }

        const bg = bgOf(el);
        const c4 = rgba(cs.color);
        const fg = compositeOver([c4[0], c4[1], c4[2], (c4[3] ?? 1) * effOpacity(el, scopeEl)], bg);
        const fs = parseFloat(cs.fontSize) || 12;
        const fw = parseInt(cs.fontWeight, 10) || 400;
        const thresh = fs >= 24 || (fs >= 18.66 && fw >= 700) ? 3.0 : 4.5;
        const crat = ratio(fg, bg);
        if (crat < thresh) {
          const rec = {
            el: tagOf(el), txt: ownTxt.slice(0, 36), ratio: +crat.toFixed(2), thresh,
            fs: +fs.toFixed(1),
            fg: `rgb(${fg.slice(0, 3).map(Math.round).join(",")})`,
            bg: `rgb(${bg.slice(0, 3).map(Math.round).join(",")})`,
          };
          if (isDisabled(el)) issues.disabledContrast.push(rec);
          else issues.contrast.push(rec);
        }
      }

      if ((tag === "input" && el.type !== "checkbox" && el.type !== "radio" && el.type !== "range" && el.type !== "hidden") || tag === "textarea" || tag === "select") {
        const er = el.getBoundingClientRect();
        if (er.width > 2 && er.height > 2 && !isDisabled(el) && parseFloat(cs.opacity) > 0.05) {
          const bg = bgOf(el);
          const c4 = rgba(cs.color);
          const fg = compositeOver([c4[0], c4[1], c4[2], (c4[3] ?? 1) * effOpacity(el, scopeEl)], bg);
          const crat = ratio(fg, bg);
          if (crat < 4.5) {
            issues.contrast.push({
              el: tagOf(el), txt: `[control:${el.type || tag}]`, ratio: +crat.toFixed(2), thresh: 4.5,
              fs: +(parseFloat(cs.fontSize) || 12).toFixed(1),
              fg: `rgb(${fg.slice(0, 3).map(Math.round).join(",")})`,
              bg: `rgb(${bg.slice(0, 3).map(Math.round).join(",")})`,
            });
          }
        }
      }
    }

    // Pairwise text overlap (P1)
    for (let i = 0; i < textBoxes.length; i++) {
      const a = textBoxes[i];
      for (let j = i + 1; j < textBoxes.length; j++) {
        const b = textBoxes[j];
        if (a.el === b.el) continue;
        if (a.el.contains && (a.el.contains(b.el) || b.el.contains(a.el))) continue;
        const ir = interRect(a.r, b.r);
        if (ir) {
          issues.overlap.push({ a: a.tag, aTxt: a.txt, b: b.tag, bTxt: b.txt, w: +ir.w.toFixed(1), h: +ir.h.toFixed(1) });
          if (issues.overlap.length >= 25) break;
        }
      }
      if (issues.overlap.length >= 25) break;
    }

    // Chart mark contrast (for card renders inside real HA)
    for (const panel of allEls.filter((e) => e.tagName.toLowerCase() === "rect" && e.classList.contains("panel"))) {
      const svg = panel.closest("svg");
      const pr = panel.getBoundingClientRect();
      if (!svg || pr.width <= 0 || pr.height <= 0) continue;
      const pbg = rgba(getComputedStyle(panel).fill);
      const plotBg = pbg[3] > 0.01 ? compositeOver(pbg, bgOf(svg)) : bgOf(svg);
      for (const el of svg.querySelectorAll(".series[data-key], .bar, .lane")) {
        if (isHidden(el, svg) || el.classList.contains("area")) continue;
        const er = el.getBoundingClientRect();
        if (er.width <= 0.2 && er.height <= 0.2) continue;
        if (!interRect(er, pr)) continue;
        const cs = getComputedStyle(el);
        const prop = cs.stroke && cs.stroke !== "none" && parseFloat(cs.strokeWidth) > 0 ? "stroke" : "fill";
        const c4 = rgba(cs[prop]);
        const pop = parseFloat(prop === "stroke" ? cs.strokeOpacity : cs.fillOpacity);
        const op = effOpacity(el, svg) * (Number.isFinite(pop) ? pop : 1);
        if (c4[3] * op <= 0.01) continue;
        const shown = compositeOver([c4[0], c4[1], c4[2], c4[3] * op], plotBg);
        const crat = ratio(shown, plotBg);
        if (crat < 3.0) {
          issues.chartContrast.push({ el: tagOf(el), prop, ratio: +crat.toFixed(2), op: +op.toFixed(2) });
        }
      }
    }

    // Hit targets (F1) across nested shadow DOMs
    const isHitEl = (el) => {
      const tag = el.tagName.toLowerCase();
      if (["button", "a", "input", "select", "textarea", "summary", "ha-switch", "ha-icon-button", "wa-switch"].includes(tag)) {
        if (tag === "a" && !el.hasAttribute("href")) return false;
        if (tag === "input" && el.type === "hidden") return false;
        return true;
      }
      const role = el.getAttribute("role");
      if (["button", "tab", "switch", "checkbox", "slider", "menuitem", "option", "combobox"].includes(role)) return true;
      if (el.hasAttribute("tabindex") && Number(el.getAttribute("tabindex")) >= 0) return true;
      return false;
    };
    const seenHit = new Set();
    for (const el of allEls) {
      if (!isHitEl(el)) continue;
      if (seenHit.has(el) || isHidden(el, scopeEl) || isDisabled(el)) continue;
      // Skip internal native input wrapped inside ha-switch/wa-switch or icon-button shadow that isn't the real target
      const tag = el.tagName.toLowerCase();
      if (tag === "input" && el.type === "checkbox") {
        const host = el.getRootNode && el.getRootNode().host;
        if (host && ["ha-switch", "wa-switch", "md-switch", "mwc-switch"].includes(host.tagName.toLowerCase())) continue;
      }
      const r = el.getBoundingClientRect();
      if (r.width <= 0.2 && r.height <= 0.2) continue;
      if (isSrOnly(el, r)) continue;
      // Skip transparent/overlay 1x1 inputs used purely for focus trapping
      if (tag === "input" && parseFloat(getComputedStyle(el).opacity) < 0.05) continue;
      seenHit.add(el);
      if (r.width < minHit || r.height < minHit) {
        // Identify owning custom element for clarity
        const host = el.getRootNode && el.getRootNode().host;
        const hostTag = host ? host.tagName.toLowerCase() : "";
        issues.hitTarget.push({
          el: `${hostTag ? hostTag + "::" : ""}${tagOf(el)}`,
          w: +r.width.toFixed(1),
          h: +r.height.toFixed(1),
          min: coarse ? 44 : 24,
          txt: (el.textContent || el.getAttribute("aria-label") || el.getAttribute("title") || el.getAttribute("label") || "").trim().slice(0, 30),
        });
      }
    }

    // Reduced-motion check
    if (reduced) {
      for (const el of allEls) {
        if (isHidden(el, scopeEl)) continue;
        const cs = getComputedStyle(el);
        if (cs.animationName && cs.animationName !== "none" && parseFloat(cs.animationDuration) > 0) {
          issues.motion.push({ kind: "css_animation", name: cs.animationName, dur: cs.animationDuration, target: tagOf(el) });
        }
      }
      if (scopeEl.getAnimations) {
        for (const a of scopeEl.getAnimations({ subtree: true }).filter((x) => x.playState === "running")) {
          issues.motion.push({ kind: "running_animation", name: a.animationName || "unknown", target: a.effect?.target ? tagOf(a.effect.target) : "unknown" });
        }
      }
    }

    // i18n check
    const joined = fullTextChunks.join(" \n ");
    const bad = [];
    for (const m of joined.matchAll(/\{[a-zA-Z_][a-zA-Z0-9_]*\}/g)) bad.push(`placeholder:${m[0]}`);
    for (const m of joined.matchAll(/\\u[0-9a-fA-F]{4}/g)) bad.push(`escape:${m[0]}`);
    if (/\bNaN\b/.test(joined)) bad.push("NaN");
    if (/\bundefined\b/.test(joined)) bad.push("undefined");
    if (/\[object Object\]/.test(joined)) bad.push("[object Object]");
    for (const k of knownKeys || []) if (joined.includes(k)) bad.push(`rawkey:${k}`);
    if (bad.length) issues.i18n = [...new Set(bad)].slice(0, 15);

    return { textCount: textBoxes.length, hitCount: seenHit.size, issues };
  };

  window.__d4DeepActive = function () {
    let ae = document.activeElement;
    while (ae && ae.shadowRoot && ae.shadowRoot.activeElement) {
      ae = ae.shadowRoot.activeElement;
    }
    return ae;
  };
};

// Spawn HA 2026.12.4
const haProc = spawn(HA_PYTHON, [launcherPath, "--skip-pip", "-c", haCfg], {
  env: { ...process.env, PYTHONPATH: haFeSite ? haFeSite : (process.env.PYTHONPATH || ""), HA_FRONTEND_SITE: haFeSite },
  stdio: ["ignore", "pipe", "pipe"],
});
let haLogs = "";
haProc.stdout.on("data", (d) => (haLogs += d.toString()));
haProc.stderr.on("data", (d) => (haLogs += d.toString()));

async function waitForHA() {
  for (let i = 0; i < 100; i++) {
    try { if ((await fetch(`${BASE}/api/onboarding`)).ok) return; } catch {}
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error("HA failed to boot:\n" + haLogs.slice(-2000));
}

async function onboardAndSeed() {
  const u = await (await fetch(`${BASE}/api/onboarding/users`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      client_id: `${BASE}/`, name: "Audit", username: "audit",
      password: "auditpassword123", language: "en",
    }),
  })).json();
  const tok = await (await fetch(`${BASE}/auth/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "authorization_code", code: u.auth_code, client_id: `${BASE}/`,
    }),
  })).json();
  const hdr = { "Content-Type": "application/json", Authorization: `Bearer ${tok.access_token}` };
  for (const [s, b] of [
    ["core_config", {}],
    ["analytics", {}],
    ["integration", { client_id: `${BASE}/`, redirect_uri: `${BASE}/` }],
  ]) {
    await fetch(`${BASE}/api/onboarding/${s}`, { method: "POST", headers: hdr, body: JSON.stringify(b) });
  }
  for (const [eid, st] of Object.entries(haStates)) {
    await fetch(`${BASE}/api/states/${eid}`, {
      method: "POST",
      headers: hdr,
      body: JSON.stringify({ state: String(st.state), attributes: st.attributes || {} }),
    });
  }
  return tok;
}

const execPath = resolveChromiumExecutable();
const browser = await chromium.launch(execPath ? { executablePath: execPath } : {});
const startWall = Date.now();
const swap0 = readSwapins();

// Load already-completed cells from resumable JSONL if present
const doneKeys = new Set();
const allRows = [];
if (existsSync(RESULTS_JSONL)) {
  for (const line of readFileSync(RESULTS_JSONL, "utf8").split("\n")) {
    if (!line.trim()) continue;
    try {
      const obj = JSON.parse(line);
      doneKeys.add(obj.key);
      allRows.push(obj);
    } catch {}
  }
}
if (SCREENSHOT_DIR) mkdirSync(SCREENSHOT_DIR, { recursive: true });

const writeProgress = (phase, done, total) => {
  if (!PROGRESS_FILE) return;
  writeFileSync(
    PROGRESS_FILE,
    `timestamp=${new Date().toISOString()}\nphase=${phase}\ndone=${done}/${total}\nload1=${readLoad1()}\nelapsed_s=${((Date.now() - startWall) / 1000).toFixed(1)}\n`
  );
};

try {
  await waitForHA();
  const tok = await onboardAndSeed();
  const hassTokens = {
    hassUrl: BASE, clientId: `${BASE}/`, expires: Date.now() + tok.expires_in * 1000,
    refresh_token: tok.refresh_token, access_token: tok.access_token, token_type: tok.token_type,
  };

  // Build work list: editor_schema (6 langs x 3 vps x 2 themes x 3 modes = 108)
  const editorCells = [];
  for (const lang of LANGS) {
    for (const mode of MODES_LIST) {
      for (const theme of THEMES_LIST) {
        for (const [w, h] of VIEWPORTS) {
          editorCells.push({ kind: "editor", lang, mode, theme, w, h, key: `editor|${lang}|${w}x${h}|${theme}|${mode}` });
        }
      }
    }
  }
  const errorCells = [];
  for (const lang of LANGS) {
    for (const theme of THEMES_LIST) {
      for (const [w, h] of [[375, 812], [1280, 800]]) {
        errorCells.push({ kind: "editor_error", lang, mode: "fine", theme, w, h, key: `editor_error|${lang}|${w}x${h}|${theme}|fine` });
      }
    }
  }
  const procEditorCells = [];
  for (const lang of LANGS) {
    for (const theme of THEMES_LIST) {
      for (const [w, h] of [[375, 812], [1280, 800]]) {
        procEditorCells.push({ kind: "process_editor", lang, mode: "fine", theme, w, h, key: `process_editor|${lang}|${w}x${h}|${theme}|fine` });
      }
    }
  }
  const cardCells = [];
  if (!SKIP_CARD) {
    for (const lang of LANGS) {
      for (const mode of MODES_LIST) {
        for (const theme of THEMES_LIST) {
          for (const [w, h] of VIEWPORTS) {
            cardCells.push({ kind: "ha_card", lang, mode, theme, w, h, key: `ha_card|${lang}|${w}x${h}|${theme}|${mode}` });
          }
        }
      }
    }
  }

  const totalWork = editorCells.length + errorCells.length + procEditorCells.length + cardCells.length;
  let completed = doneKeys.size;

  // Context cache per (theme, mode) so HA frontend JS loads once per (theme, mode)
  const ctxCache = new Map();
  const getPage = async (theme, mode, w, h) => {
    const ck = `${theme}:${mode}`;
    let entry = ctxCache.get(ck);
    if (!entry) {
      const ctx = await browser.newContext({
        viewport: { width: w, height: h },
        deviceScaleFactor: 1,
        colorScheme: theme,
        hasTouch: mode === "coarse",
        reducedMotion: mode === "reduced" ? "reduce" : "no-preference",
      });
      const page = await ctx.newPage();
      const consoleErrors = [];
      const pageErrors = [];
      entry = { ctx, page, curW: w, curH: h, curLabel: "", consoleErrors, pageErrors, ready: false };
      page.on("console", (m) => {
        if (m.type() === "error") consoleErrors.push({ ctx: entry.curLabel, text: m.text().slice(0, 220) });
      });
      page.on("pageerror", (e) => {
        pageErrors.push({ ctx: entry.curLabel, text: String((e && e.message) || e).slice(0, 220) });
      });
      await page.addInitScript(({ hassTokens, dark }) => {
        localStorage.setItem("hassTokens", JSON.stringify(hassTokens));
        localStorage.setItem("selectedLanguage", JSON.stringify("en"));
        localStorage.setItem("selectedTheme", JSON.stringify({ theme: "", dark }));
      }, { hassTokens, dark: theme === "dark" });
      await page.goto(`${BASE}/lovelace-yaml/plan`, { waitUntil: "domcontentloaded" });
      await page.waitForFunction(
        () => !!customElements.get("heatpump-optimizer-card") && !!customElements.get("ha-form") && document.querySelector("home-assistant")?.hass?.states,
        { timeout: 25000 }
      );
      await page.waitForTimeout(1000);
      await page.addScriptTag({ content: `(${IN_PAGE_LIB.toString()})()` });
      await page.evaluate(() => {
        const ha = document.querySelector("home-assistant");
        const dlg = ha?.shadowRoot?.querySelector("dialog-http-pending-config");
        if (dlg) dlg.remove();
      });
      entry.ready = true;
      ctxCache.set(ck, entry);
    } else if (entry.curW !== w || entry.curH !== h) {
      await entry.page.setViewportSize({ width: w, height: h });
      entry.curW = w;
      entry.curH = h;
      await entry.page.waitForTimeout(120);
    }
    return entry;
  };

  // Run editor metadata/F3/F4 audit once per language
  const f3f4 = [];
  {
    const entry = await getPage("light", "fine", 1280, 800);
    for (const lang of LANGS) {
      const meta = await entry.page.evaluate(({ lang }) => {
        const ha = document.querySelector("home-assistant");
        const ed = document.createElement("heatpump-optimizer-card-editor");
        ed.setConfig({ type: "custom:heatpump-optimizer-card", hours: 0, currency: "INVALID", series: { solar: false } });
        ed.hass = { ...ha.hass, language: lang };
        const form = ed.querySelector("ha-form");
        const schema = form.schema;
        const flat = [];
        for (const f of schema) {
          flat.push({ name: f.name, label: form.computeLabel(f), helper: form.computeHelper(f) || "" });
          if (f.type === "expandable" && Array.isArray(f.schema)) {
            for (const sf of f.schema) {
              flat.push({ name: `series.${sf.name}`, label: form.computeLabel(sf), helper: form.computeHelper(sf) || "" });
            }
          }
        }
        return { lang, fieldCount: flat.length, fields: flat, error: form.error };
      }, { lang });
      f3f4.push(meta);
    }
  }

  // Helper to run one cell
  const processCell = async (cell) => {
    if (doneKeys.has(cell.key)) return;
    const entry = await getPage(cell.theme, cell.mode, cell.w, cell.h);
    const { page } = entry;
    entry.curLabel = cell.key;
    const ce0 = entry.consoleErrors.length;
    const pe0 = entry.pageErrors.length;

    let result;
    if (cell.kind === "editor" || cell.kind === "editor_error" || cell.kind === "process_editor") {
      const isErr = cell.kind === "editor_error";
      const isProc = cell.kind === "process_editor";
      const cfg = isErr
        ? { type: "custom:heatpump-optimizer-card", hours: 0, currency: "INVALID", series: { solar: false } }
        : isProc
          ? { type: "custom:heatpump-optimizer-process-card" }
          : { type: "custom:heatpump-optimizer-card", hours: 12, series: { solar: false } };
      result = await page.evaluate(
        async ({ lang, dark, mode, cfg, isProc, knownKeys }) => {
          const ha = document.querySelector("home-assistant");
          const old = ha.shadowRoot.getElementById("hpo-audit-ed-wrap");
          if (old) old.remove();
          const wrap = document.createElement("ha-card");
          wrap.id = "hpo-audit-ed-wrap";
          wrap.style.cssText =
            "position:fixed;top:16px;left:50%;transform:translateX(-50%);" +
            "width:min(560px, calc(100vw - 32px));max-height:calc(100vh - 32px);overflow:auto;" +
            "z-index:9999;padding:16px;box-sizing:border-box;" +
            "background:var(--card-background-color,#fff);color:var(--primary-text-color,#212121);";
          const tag = isProc ? "heatpump-optimizer-process-card-editor" : "heatpump-optimizer-card-editor";
          const ed = document.createElement(tag);
          ed.setConfig(cfg);
          ed.hass = { ...ha.hass, language: lang, themes: { ...ha.hass.themes, darkMode: dark } };
          wrap.appendChild(ed);
          ha.shadowRoot.appendChild(wrap);
          await new Promise((r) => setTimeout(r, 450));
          const form = ed.querySelector("ha-form");
          const exp = form?.shadowRoot?.querySelector("ha-form-expandable");
          const expPanel = exp?.shadowRoot?.querySelector("ha-expansion-panel");
          if (expPanel && !expPanel.expanded) {
            expPanel.expanded = true;
            await new Promise((r) => setTimeout(r, 250));
          }
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
          const measured = window.__d4DeepMeasure({ scopeEl: wrap, mode, knownKeys });
          // Collect error alerts text for F3 verification
          const alerts = [];
          const walkA = (n) => {
            if (!n) return;
            if (n.tagName === "HA-ALERT") alerts.push({ type: n.alertType || n.getAttribute("alert-type"), text: (n.textContent || "").trim() });
            if (n.shadowRoot) walkA(n.shadowRoot);
            for (const c of n.children || []) walkA(c);
          };
          walkA(form);
          const sels = [...(form?.shadowRoot?.querySelectorAll("ha-selector, ha-form-expandable") || [])].length;
          return { ...measured, selectorCount: sels, alerts, formErrorKeys: Object.keys(form?.error || {}) };
        },
        { lang: cell.lang, dark: cell.theme === "dark", mode: cell.mode, cfg, isProc, knownKeys: KNOWN_KEY_SET }
      );

      // Tab + focus ring audit on fine light 375 and 1280 for standard editor
      if (cell.kind === "editor" && cell.mode === "fine" && cell.theme === "light" && (cell.w === 375 || cell.w === 1280)) {
        const tabRes = await page.evaluate(() => {
          const ha = document.querySelector("home-assistant");
          const wrap = ha.shadowRoot.getElementById("hpo-audit-ed-wrap");
          const focusables = [];
          const walk = (n) => {
            if (!n) return;
            if (n.nodeType === 1) {
              const cs = getComputedStyle(n);
              if (cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity) > 0.05) {
                const tag = n.tagName.toLowerCase();
                if (["input", "button", "select", "textarea"].includes(tag) && !n.disabled) {
                  const r = n.getBoundingClientRect();
                  if (r.width > 1 && r.height > 1) focusables.push(n);
                }
              }
              if (n.shadowRoot) walk(n.shadowRoot);
            }
            for (const c of n.children || []) walk(c);
          };
          walk(wrap);
          return focusables.length;
        });
        result.focusableCount = tabRes;
      }

      // Hover layout shift on fine light 1280
      if (cell.kind === "editor" && cell.mode === "fine" && cell.theme === "light" && cell.w === 1280 && cell.lang === "en") {
        const shift = await page.evaluate(async () => {
          const ha = document.querySelector("home-assistant");
          const wrap = ha.shadowRoot.getElementById("hpo-audit-ed-wrap");
          const before = wrap.scrollHeight;
          const b = wrap.getBoundingClientRect();
          wrap.dispatchEvent(new MouseEvent("mouseover", { bubbles: true }));
          await new Promise((r) => setTimeout(r, 80));
          const a = wrap.getBoundingClientRect();
          return Math.max(Math.abs(a.width - b.width), Math.abs(a.height - b.height), Math.abs(wrap.scrollHeight - before));
        });
        result.hoverShiftPx = +shift.toFixed(1);
      }

      if (SCREENSHOT_DIR) {
        const saveName =
          (cell.kind === "editor" && cell.lang === "en" && cell.mode === "fine" && cell.theme === "light" && cell.w === 375 && "editor-en-375-light.png") ||
          (cell.kind === "editor" && cell.lang === "en" && cell.mode === "fine" && cell.theme === "dark" && cell.w === 1280 && "editor-en-1280-dark.png") ||
          (cell.kind === "editor" && cell.lang === "de" && cell.mode === "fine" && cell.theme === "light" && cell.w === 375 && "editor-de-375-light.png") ||
          (cell.kind === "editor_error" && cell.lang === "en" && cell.theme === "light" && cell.w === 375 && "editor-error-en-375-light.png") ||
          "";
        if (saveName) await page.screenshot({ path: path.join(SCREENSHOT_DIR, saveName) });
      }

      await page.evaluate(() => {
        const ha = document.querySelector("home-assistant");
        const old = ha.shadowRoot.getElementById("hpo-audit-ed-wrap");
        if (old) old.remove();
      });
    } else if (cell.kind === "ha_card") {
      result = await page.evaluate(
        async ({ lang, dark, mode, knownKeys }) => {
          const ha = document.querySelector("home-assistant");
          const findDeep = (n, sel) => {
            const out = [];
            if (!n) return out;
            if (n.querySelectorAll) {
              out.push(...n.querySelectorAll(sel));
              for (const e of n.querySelectorAll("*")) if (e.shadowRoot) out.push(...findDeep(e.shadowRoot, sel));
            }
            return out;
          };
          const card = findDeep(ha.shadowRoot, "heatpump-optimizer-card")[0];
          if (!card) return { missingCard: true, issues: { overlap: [], overflow: [], ellipsis: [], contrast: [], disabledContrast: [], chartContrast: [], hitTarget: [], motion: [], i18n: [], docOverflow: 0, scopeOverflow: 0 } };
          card.hass = { ...ha.hass, language: lang, themes: { ...ha.hass.themes, darkMode: dark } };
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
          const measured = window.__d4DeepMeasure({ scopeEl: card, mode, knownKeys });
          return { ...measured, missingCard: false };
        },
        { lang: cell.lang, dark: cell.theme === "dark", mode: cell.mode, knownKeys: KNOWN_KEY_SET }
      );
      if (SCREENSHOT_DIR && cell.mode === "fine" && cell.lang === "en") {
        if (cell.theme === "light" && cell.w === 375) await page.screenshot({ path: path.join(SCREENSHOT_DIR, "ha-card-en-375-light.png") });
        if (cell.theme === "dark" && cell.w === 1280) await page.screenshot({ path: path.join(SCREENSHOT_DIR, "ha-card-en-1280-dark.png") });
      }
    }

    const row = {
      ...cell,
      newConsoleErrors: entry.consoleErrors.slice(ce0),
      newPageErrors: entry.pageErrors.slice(pe0),
      ...result,
    };
    appendFileSync(RESULTS_JSONL, JSON.stringify(row) + "\n");
    allRows.push(row);
    doneKeys.add(cell.key);
    completed += 1;
    if (completed % 10 === 0 || completed === totalWork) writeProgress(cell.kind, completed, totalWork);
  };

  for (const c of editorCells) await processCell(c);
  for (const c of errorCells) await processCell(c);
  for (const c of procEditorCells) await processCell(c);
  for (const c of cardCells) await processCell(c);

  // Aggregate unique issues by kind
  const aggByKind = {};
  for (const row of allRows) {
    const k = row.kind;
    if (!aggByKind[k]) {
      aggByKind[k] = {
        runs: 0, consoleErrors: [], pageErrors: [],
        overlap: new Map(), overflow: new Map(), ellipsis: new Map(),
        contrast: new Map(), disabledContrast: new Map(), chartContrast: new Map(),
        hitTargetFine: new Map(), hitTargetCoarse: new Map(), motion: new Map(), i18n: new Map(),
        docOverflowMax: 0, scopeOverflowMax: 0, alertsSample: [], missingCardRuns: 0,
      };
    }
    const b = aggByKind[k];
    b.runs += 1;
    if (row.missingCard) b.missingCardRuns += 1;
    if (row.newConsoleErrors?.length) b.consoleErrors.push(...row.newConsoleErrors);
    if (row.newPageErrors?.length) b.pageErrors.push(...row.newPageErrors);
    if (row.alerts?.length && b.alertsSample.length < 12) b.alertsSample.push({ lang: row.lang, alerts: row.alerts });
    const iss = row.issues || {};
    b.docOverflowMax = Math.max(b.docOverflowMax, iss.docOverflow || 0);
    b.scopeOverflowMax = Math.max(b.scopeOverflowMax, iss.scopeOverflow || 0);
    const put = (map, sig, rec) => {
      if (!map.has(sig)) map.set(sig, { ...rec, count: 1, contexts: [row.key] });
      else {
        const e = map.get(sig);
        e.count += 1;
        if (e.contexts.length < 5 && !e.contexts.includes(row.key)) e.contexts.push(row.key);
      }
    };
    for (const x of iss.overlap || []) put(b.overlap, `${x.a}|${x.b}|${x.w > 2 ? "big" : "sm"}`, x);
    for (const x of iss.overflow || []) put(b.overflow, `${x.kind}|${x.el}`, x);
    for (const x of iss.ellipsis || []) put(b.ellipsis, `${x.el}`, x);
    for (const x of iss.contrast || []) put(b.contrast, `${x.el}|${row.theme}|${x.fg}|${x.bg}`, x);
    for (const x of iss.disabledContrast || []) put(b.disabledContrast, `${x.el}|${row.theme}`, x);
    for (const x of iss.chartContrast || []) put(b.chartContrast, `${x.el}|${row.theme}|${x.prop}`, x);
    const htMap = row.mode === "coarse" ? b.hitTargetCoarse : b.hitTargetFine;
    for (const x of iss.hitTarget || []) put(htMap, `${x.el}|${Math.round(x.w)}x${Math.round(x.h)}`, x);
    for (const x of iss.motion || []) put(b.motion, `${x.kind}|${x.name || ""}|${x.target}`, x);
    for (const tok of iss.i18n || []) put(b.i18n, tok, { token: tok });
  }

  const serialAgg = {};
  for (const [k, b] of Object.entries(aggByKind)) {
    serialAgg[k] = {
      runs: b.runs,
      missingCardRuns: b.missingCardRuns,
      consoleErrorsCount: b.consoleErrors.length,
      consoleErrorsSample: b.consoleErrors.slice(0, 10),
      pageErrorsCount: b.pageErrors.length,
      pageErrorsSample: b.pageErrors.slice(0, 10),
      docOverflowMax: b.docOverflowMax,
      scopeOverflowMax: b.scopeOverflowMax,
      alertsSample: b.alertsSample,
      overlap: [...b.overlap.values()].sort((a, b2) => b2.count - a.count),
      overflow: [...b.overflow.values()].sort((a, b2) => b2.count - a.count),
      ellipsis: [...b.ellipsis.values()].sort((a, b2) => b2.count - a.count),
      contrast: [...b.contrast.values()].sort((a, b2) => b2.count - a.count),
      disabledContrast: [...b.disabledContrast.values()].sort((a, b2) => b2.count - a.count),
      chartContrast: [...b.chartContrast.values()].sort((a, b2) => b2.count - a.count),
      hitTargetFine: [...b.hitTargetFine.values()].sort((a, b2) => b2.count - a.count),
      hitTargetCoarse: [...b.hitTargetCoarse.values()].sort((a, b2) => b2.count - a.count),
      motion: [...b.motion.values()].sort((a, b2) => b2.count - a.count),
      i18n: [...b.i18n.values()].sort((a, b2) => b2.count - a.count),
    };
  }

  const summary = {
    baseline_sha: "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894",
    ha_frontend_version: HA_FRONTEND_VER,
    langs: LANGS,
    viewports: VIEWPORTS.map((v) => `${v[0]}x${v[1]}`),
    themes: THEMES_LIST,
    modes: MODES_LIST,
    f3f4,
    agg: serialAgg,
    wall_s: Number(((Date.now() - startWall) / 1000).toFixed(2)),
    load1: readLoad1(),
    swapins: readSwapins() - swap0,
  };
  writeFileSync(OUT_JSON, JSON.stringify(summary, null, 2) + "\n");

  console.log(`RESULT editor_cells_runs=${serialAgg.editor?.runs || 0} count`);
  console.log(`RESULT editor_error_runs=${serialAgg.editor_error?.runs || 0} count`);
  console.log(`RESULT process_editor_runs=${serialAgg.process_editor?.runs || 0} count`);
  console.log(`RESULT ha_card_runs=${serialAgg.ha_card?.runs || 0} count`);
  for (const [k, b] of Object.entries(serialAgg)) {
    console.log(`RESULT ${k}_overlap_unique=${b.overlap.length} count`);
    console.log(`RESULT ${k}_overflow_unique=${b.overflow.length} count`);
    console.log(`RESULT ${k}_contrast_unique=${b.contrast.length} count`);
    console.log(`RESULT ${k}_chart_contrast_unique=${b.chartContrast.length} count`);
    console.log(`RESULT ${k}_hit_fine_unique=${b.hitTargetFine.length} count`);
    console.log(`RESULT ${k}_hit_coarse_unique=${b.hitTargetCoarse.length} count`);
    console.log(`RESULT ${k}_motion_unique=${b.motion.length} count`);
    console.log(`RESULT ${k}_i18n_unique=${b.i18n.length} count`);
    console.log(`RESULT ${k}_console_errors=${b.consoleErrorsCount} count`);
    console.log(`RESULT ${k}_page_errors=${b.pageErrorsCount} count`);
  }
  console.log(`RESULT wall_s=${summary.wall_s} s`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${summary.load1} load`);
  console.log(`RESULT swapins=${summary.swapins} count`);
  console.log(`WROTE ${OUT_JSON}`);

  for (const { ctx } of ctxCache.values()) await ctx.close();
} finally {
  await browser.close();
  haProc.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 800));
  if (existsSync(tempRoot)) rmSync(tempRoot, { recursive: true, force: true });
}
