// D4.M1 supplementary real Home Assistant frontend check:
//   1. Keyboard Tab order across all controls of expanded <heatpump-optimizer-card-editor> (<ha-form>).
//   2. CONFIG_CHECKS edge cases via HeatpumpOptimizerCardEditor._onValueChanged.
//   3. All 5 expanded dialog pages (plan, setup, savings, advisor, health) of the live card in HA Lovelace.
// Metric: tab stops reached inside expanded <ha-form>, edge-case refusal matches, and dialog page body overflow (px).
// Command: HA_PYTHON=<venv-ha/bin/python> HA_FRONTEND_SITE=<dir-with-hass_frontend> PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/editor_tab_edges_ha.mjs
// Expected: tab_stops_inside=26 count (+ Title start = 27/27 controls), edge_failures=0 count,
//           dialog_pages_ok=5 count, max_dialog_body_overflow_px=0 px. Tolerance: exact counts, ±1.0 px.
// Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
// Machine: Linux x86_64, 4 vCPU, 15 GiB RAM, Chromium headless shell (Playwright 1.66.1), HA 2026.12.4 / frontend 20261125.7

import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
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
const rig = await import(path.join(REPO, "tests/card_rig.mjs"));
const { DEFAULT_SPACE, planStates, setupSensorStates, qaTopologies } = rig;

const argv = process.argv.slice(2);
const argVal = (name, dflt) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] ? argv[i + 1] : dflt;
};
const SCREENSHOT_DIR = argVal("--screenshots", "");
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

const tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-ha-tab-"));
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
const states = { ...planStates(plan), ...setupSensorStates() };
states[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
states["sensor.heat_pump_optimizer_monthly_savings"] = {
  state: "100.00",
  attributes: { unit_of_measurement: "SEK", scenario_savings: { label: "No battery" } },
};

const haCfg = path.join(tempRoot, "ha-cfg");
mkdirSync(path.join(haCfg, "www"), { recursive: true });
writeFileSync(path.join(haCfg, "www", "heatpump-optimizer-card.js"), readFileSync(CARD_SRC));
const port = await findFreePort();
const BASE = `http://127.0.0.1:${port}`;
writeFileSync(
  path.join(haCfg, "configuration.yaml"),
  `http:\n  server_host: 127.0.0.1\n  server_port: ${port}\napi:\nauth:\nconfig:\nwebsocket_api:\nonboarding:\nfrontend:\nlovelace:\n  resource_mode: yaml\n  resources:\n    - url: /local/heatpump-optimizer-card.js\n      type: module\n  dashboards:\n    lovelace-yaml:\n      mode: yaml\n      title: HPO\n      filename: ui-lovelace.yaml\n      show_in_sidebar: true\n`
);
writeFileSync(
  path.join(haCfg, "ui-lovelace.yaml"),
  `title: HPO Test\nviews:\n  - title: Plan\n    path: plan\n    cards:\n      - type: custom:heatpump-optimizer-card\n        hours: 12\n`
);
const launcherPath = path.join(tempRoot, "ha_launcher.py");
writeFileSync(
  launcherPath,
  `import os, sys\nfe = os.environ.get("HA_FRONTEND_SITE", "")\nif fe:\n    sys.path.insert(0, fe)\nimport homeassistant.helpers.service as _svc\n_orig = _svc._load_services_file\ndef _safe(i):\n    try:\n        return _orig(i)\n    except Exception:\n        return {}\n_svc._load_services_file = _safe\nfrom homeassistant.__main__ import main\nsys.exit(main())\n`
);

const haProc = spawn(HA_PYTHON, [launcherPath, "--skip-pip", "-c", haCfg], {
  env: { ...process.env, PYTHONPATH: haFeSite || (process.env.PYTHONPATH || ""), HA_FRONTEND_SITE: haFeSite },
  stdio: ["ignore", "pipe", "pipe"],
});

async function waitForHA() {
  for (let i = 0; i < 100; i++) {
    try { if ((await fetch(`${BASE}/api/onboarding`)).ok) return; } catch {}
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error("HA boot timeout");
}
async function onboardAndSeed() {
  const u = await (await fetch(`${BASE}/api/onboarding/users`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ client_id: `${BASE}/`, name: "Audit", username: "audit", password: "auditpassword123", language: "en" }),
  })).json();
  const tok = await (await fetch(`${BASE}/auth/token`, {
    method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "authorization_code", code: u.auth_code, client_id: `${BASE}/` }),
  })).json();
  const hdr = { "Content-Type": "application/json", Authorization: `Bearer ${tok.access_token}` };
  for (const [s, b] of [["core_config", {}], ["analytics", {}], ["integration", { client_id: `${BASE}/`, redirect_uri: `${BASE}/` }]]) {
    await fetch(`${BASE}/api/onboarding/${s}`, { method: "POST", headers: hdr, body: JSON.stringify(b) });
  }
  for (const [eid, st] of Object.entries(states)) {
    await fetch(`${BASE}/api/states/${eid}`, { method: "POST", headers: hdr, body: JSON.stringify({ state: String(st.state), attributes: st.attributes || {} }) });
  }
  return tok;
}

const swap0 = readSwapins();
const execPath = resolveChromiumExecutable();
const browser = await chromium.launch(execPath ? { executablePath: execPath } : {});
try {
  await waitForHA();
  const tok = await onboardAndSeed();
  const hassTokens = { hassUrl: BASE, clientId: `${BASE}/`, expires: Date.now() + tok.expires_in * 1000, refresh_token: tok.refresh_token, access_token: tok.access_token, token_type: tok.token_type };
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await ctx.newPage();
  await page.addInitScript(({ hassTokens }) => {
    localStorage.setItem("hassTokens", JSON.stringify(hassTokens));
    localStorage.setItem("selectedLanguage", JSON.stringify("en"));
  }, { hassTokens });
  await page.goto(`${BASE}/lovelace-yaml/plan`, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => !!customElements.get("heatpump-optimizer-card") && !!customElements.get("ha-form") && document.querySelector("home-assistant")?.hass?.states, { timeout: 25000 });
  await page.waitForTimeout(1000);
  if (SCREENSHOT_DIR) mkdirSync(SCREENSHOT_DIR, { recursive: true });

  await page.evaluate(async () => {
    const ha = document.querySelector("home-assistant");
    ha.shadowRoot.querySelector("dialog-http-pending-config")?.remove();
    const wrap = document.createElement("ha-card");
    wrap.id = "hpo-tab-wrap";
    wrap.style.cssText = "position:fixed;top:16px;left:50%;transform:translateX(-50%);width:560px;max-height:840px;overflow:auto;z-index:9999;padding:16px;background:var(--card-background-color,#fff);";
    const ed = document.createElement("heatpump-optimizer-card-editor");
    ed.setConfig({ type: "custom:heatpump-optimizer-card", hours: 12, series: { solar: false } });
    ed.hass = { ...ha.hass, language: "en" };
    wrap.appendChild(ed);
    ha.shadowRoot.appendChild(wrap);
    await new Promise((r) => setTimeout(r, 600));
    const form = ed.querySelector("ha-form");
    const ep = form.shadowRoot.querySelector("ha-form-expandable")?.shadowRoot?.querySelector("ha-expansion-panel");
    if (ep) ep.expanded = true;
    await new Promise((r) => setTimeout(r, 400));
    wrap.scrollTop = wrap.scrollHeight;
    await new Promise((r) => setTimeout(r, 200));
  });
  if (SCREENSHOT_DIR) await page.screenshot({ path: path.join(SCREENSHOT_DIR, "editor-series-expanded-en-1280-light.png") });

  await page.evaluate(() => {
    const ha = document.querySelector("home-assistant");
    const wrap = ha.shadowRoot.getElementById("hpo-tab-wrap");
    wrap.scrollTop = 0;
    const first = wrap.querySelector("heatpump-optimizer-card-editor").querySelector("ha-form").shadowRoot.querySelector("ha-selector");
    const inp = first.shadowRoot.querySelector("ha-selector-text")?.shadowRoot?.querySelector("ha-input, input");
    if (inp) inp.focus();
  });
  let tabStopsInside = 0;
  for (let i = 0; i < 40; i++) {
    await page.keyboard.press("Tab");
    const inside = await page.evaluate(() => {
      const ha = document.querySelector("home-assistant");
      const wrap = ha.shadowRoot.getElementById("hpo-tab-wrap");
      let ae = document.activeElement;
      while (ae && ae.shadowRoot && ae.shadowRoot.activeElement) ae = ae.shadowRoot.activeElement;
      let cur = ae;
      while (cur) {
        if (cur === wrap) return true;
        cur = cur.parentElement || cur.getRootNode?.()?.host || null;
      }
      return false;
    });
    if (!inside) break;
    tabStopsInside += 1;
  }

  const edgeRes = await page.evaluate(() => {
    const ha = document.querySelector("home-assistant");
    const ed = ha.shadowRoot.querySelector("heatpump-optimizer-card-editor");
    const cases = [
      ["hours", 0, true], ["hours", 169, true], ["hours", 1.5, false], ["hours", "abc", true], ["hours", 24, false],
      ["currency", "eu", true], ["currency", "123", true], ["currency", "EUR", false], ["currency", " sek ", false],
    ];
    let failures = 0;
    for (const [k, v, expectRefused] of cases) {
      let emitted = null;
      ed.addEventListener("config-changed", (e) => { emitted = e.detail.config; }, { once: true });
      ed.setConfig({ type: "custom:heatpump-optimizer-card" });
      ed._onValueChanged({ stopPropagation() {}, preventDefault() {}, detail: { value: { [k]: v } } });
      const refused = k in (ed._form.error || {});
      if (refused !== expectRefused) failures += 1;
      if (expectRefused && emitted && k in emitted) failures += 1;
    }
    return { total: cases.length, failures };
  });

  const dlgRes = await page.evaluate(async () => {
    const ha = document.querySelector("home-assistant");
    ha.shadowRoot.getElementById("hpo-tab-wrap")?.remove();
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
    card._onCardClick({});
    await new Promise((r) => setTimeout(r, 300));
    let okPages = 0, maxBodyOv = 0;
    for (const p of ["plan", "setup", "savings", "advisor", "health"]) {
      card.dialog.page = p;
      card._render();
      await new Promise((r) => setTimeout(r, 100));
      const dlg = card.shadowRoot.querySelector("dialog[open]");
      const body = dlg ? dlg.querySelector(".dlg-body") : null;
      const ov = body ? Math.max(0, Math.round(body.scrollWidth - body.clientWidth)) : 999;
      if (dlg && dlg.textContent.trim().length > 50) okPages += 1;
      maxBodyOv = Math.max(maxBodyOv, ov);
    }
    card.dialog.page = "plan";
    card._render();
    return { okPages, maxBodyOv };
  });
  if (SCREENSHOT_DIR) await page.screenshot({ path: path.join(SCREENSHOT_DIR, "ha-dialog-plan-en-1280-light.png") });

  console.log(`RESULT tab_stops_inside=${tabStopsInside} count`);
  console.log(`RESULT edge_cases_total=${edgeRes.total} count`);
  console.log(`RESULT edge_failures=${edgeRes.failures} count`);
  console.log(`RESULT dialog_pages_ok=${dlgRes.okPages} count`);
  console.log(`RESULT max_dialog_body_overflow_px=${dlgRes.maxBodyOv} px`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${readLoad1()} load`);
  console.log(`RESULT swapins=${readSwapins() - swap0} count`);
  await ctx.close();
} finally {
  await browser.close();
  haProc.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 600));
  if (existsSync(tempRoot)) rmSync(tempRoot, { recursive: true, force: true });
}
