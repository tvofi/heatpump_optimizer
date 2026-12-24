// Judge's check for D6-s1-94: does the Escape that closes the enlarged view also discard an unsaved slot edit?
// Metric: edits_lost = 1 when a slot added in the enlarged view is gone after Escape on a menu and reopening the view.
// Control: slots counted before the edit, after it, and after closing and reopening. Command (export root):
//   NODE_PATH=$(npm root -g) node dev/audit/rounds/round12/D6/judge-catchup-m2/j_escape.mjs   Baseline d8af6f33.
import { execFileSync } from "node:child_process"; import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module"; import { tmpdir } from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const { chromium } = createRequire(import.meta.url)("playwright");
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../../../..");
const { planStates } = await import(path.join(repo, "tests/card_rig.mjs"));
const tmp = mkdtempSync(path.join(tmpdir(), "jc-")); const f = path.join(tmp, "p.json");
execFileSync("python3", ["tests/plan_view.py"], { cwd: repo, stdio: "ignore", env: { ...process.env, HPO_PLANDATA: f, PYTHONPATH: "tests/hastub" } });
const plan = JSON.parse(readFileSync(f, "utf8")); rmSync(tmp, { recursive: true });
const src = readFileSync(path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 1300, height: 900 }, timezoneId: "UTC" });
await c.clock.setFixedTime(Date.parse(plan.space_plan.forecast[0].t)); const p = await c.newPage(); await p.goto("about:blank"); await p.addScriptTag({ content: src });
await p.evaluate((s) => { const k = document.createElement("heatpump-optimizer-card"); k.style.display = "block"; document.body.appendChild(k); k.setConfig({ type: "custom:heatpump-optimizer-card" }); k.hass = { states: s, language: "en" }; window.k = k; }, planStates(plan));
const count = () => p.evaluate(() => window.k.shadowRoot.querySelectorAll("dialog[open] .slot-hit").length);
const open = () => p.evaluate(() => !!window.k.shadowRoot.querySelector("dialog[open]"));
const menu = async (n) => { await p.evaluate((i) => { const h = [...window.k.shadowRoot.querySelectorAll("dialog[open] .slot-hit")]; h[i % h.length].focus(); }, n); await p.keyboard.press("Enter"); await p.waitForTimeout(120); };
await p.locator("button.expand").click(); await p.waitForTimeout(200);
const before = await count(); await menu(0);
const items = await p.evaluate(() => [...window.k.shadowRoot.querySelectorAll(".slot-menu button")].map((x) => x.textContent.trim()));
await p.evaluate(() => { const x = [...window.k.shadowRoot.querySelectorAll(".slot-menu button")]; (x.find((q) => /remove|delete/i.test(q.textContent)) || x[0]).click(); });
await p.waitForTimeout(300); const edited = await count(); const openAfterEdit = await open();
await menu(1); await p.keyboard.press("Escape"); await p.waitForTimeout(250); const closed = !(await open());
if (closed) { await p.locator("button.expand").click(); await p.waitForTimeout(250); }
const after = await count();
console.log(`RESULT edits_lost=${edited !== before && after === before ? 1 : 0} count (menu ${JSON.stringify(items)}; slots before ${before}, edited ${edited}, after Escape and reopen ${after}; view open after the edit ${openAfterEdit}, closed by Escape ${closed})`);
await b.close();
