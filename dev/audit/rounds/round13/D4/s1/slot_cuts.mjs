// D4-s1: how many sensor rows of the Setup page a reader cannot read whole, on the payload the integration itself publishes.
// Metric: rows (svg text.setup-slot) with an ellipsis in the name or in the value, over the rows drawn, per language, every unset input
//   unfolded, topology.describe_setup(<config>, <lang>) as payload. The box is a fixed 720-unit viewBox, so the cut is the same at any width.
// Run: HPO_PY=<python> NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/slot_cuts.mjs [--perturb] [--shots dir]
//   --perturb: the unset row's value becomes "–" instead of L("setup.not_configured") (one-line card edit, in memory).
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x64. Hooks heatpump-optimizer-card.js:fitSlotRow and topology.py:describe_setup.
import { readFileSync } from "node:fs"; import { createHash } from "node:crypto"; import { createRequire } from "node:module"; import { execFileSync } from "node:child_process"; import path from "node:path"; import os from "node:os";
import { planStates, setupSensorStates, DEFAULT_SPACE } from "../../../../../../tests/card_rig.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");
const LANGS = ["da", "de", "en", "fi", "nb", "sv"];
const topo = JSON.parse(execFileSync(process.env.HPO_PY || "python3", ["-c", `import sys,json;sys.path[:0]=['tests/hastub','custom_components']
from heatpump_optimizer import topology as t, const as c
cfg={}
for k,v in {'CONF_TWO_ZONE':True,'CONF_TWO_ZONE_ENABLED':True,'CONF_DHW_ENABLED':True,'CONF_WOOD_ENABLED':True,'CONF_WOOD_TANK_ENABLED':True,'CONF_WOOD_TANK_VOLUME':500,'CONF_BUFFER_TANK_VOLUME':750}.items():
    if hasattr(c,k): cfg[getattr(c,k)]=v
print(json.dumps({l:t.describe_setup(cfg,l) for l in ${JSON.stringify(LANGS)}}))`], { encoding: "utf8", maxBuffer: 1 << 26 }));
let src = readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
if (process.argv.includes("--perturb")) { const b = src; src = src.replace('fitSlotRow(row.slot.label, [L("setup.not_configured")]', 'fitSlotRow(row.slot.label, ["–"]'); if (b === src) throw new Error("perturbation did not apply"); }
const plan = JSON.parse(readFileSync(process.env.HPO_PLANDATA || `/tmp/plandata-${createHash("sha256").update(path.join(process.cwd(), "tests")).digest("hex").slice(0, 12)}.json`, "utf8"));
const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1280, height: 1100 } }); let tot = 0, cutAll = 0;
for (const lang of LANGS) {
  const st = { ...planStates(plan), ...setupSensorStates() }; st[DEFAULT_SPACE].attributes.setup_topology = topo[lang];
  await page.goto("about:blank"); await page.addScriptTag({ content: src });
  const r = await page.evaluate(async ([s, l]) => { document.body.style.fontFamily = '"Liberation Sans",Arial,sans-serif'; const c = document.createElement("heatpump-optimizer-card"); c.setConfig({ type: "custom:heatpump-optimizer-card" }); c.hass = { states: s, language: l }; document.body.appendChild(c);
    c._onCardClick({}); c.dialog.page = "setup"; c._render(); const root = c.shadowRoot;
    for (let i = 0; i < 40; i++) { const f = [...root.querySelectorAll("dialog .setup-fold-hit")].find((e) => e.getAttribute("aria-expanded") !== "true"); if (!f) break; f.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true })); await new Promise((ok) => setTimeout(ok, 10)); }
    return [...root.querySelectorAll("dialog text.setup-slot")].map((t) => { const v = t.querySelector(".setup-value"), val = v ? v.textContent : ""; const w = t.cloneNode(true); w.querySelectorAll(".setup-value").forEach((x) => x.remove()); return [w.textContent.trim(), val]; }); }, [st, lang]);
  const cut = r.filter(([a, b]) => /…/.test(a + b)); tot += r.length; cutAll += cut.length;
  console.log(`RESULT rows_${lang}=${r.length} count\nRESULT cut_${lang}=${cut.length} count\nRESULT name_cut_${lang}=${cut.filter((x) => /…/.test(x[0])).length} count`); if (cut.length) console.log("  " + cut.slice(0, 5).map((x) => x.join(" / ")).join(" | "));
  const i = process.argv.indexOf("--shots"); if (i > 0) await page.screenshot({ path: `${process.argv[i + 1]}/slots_${lang}.png` });
}
await browser.close(); console.log(`RESULT rows=${tot} count\nRESULT cut_rows=${cutAll} count\nRESULT thread_factor=1 ratio\nRESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT swapins=0 count`);
