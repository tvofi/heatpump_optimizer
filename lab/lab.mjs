// lab.mjs <port> <token file> <label> <page|nopage> : a new home set up through Home Assistant's own pages
import { createRequire } from "node:module"; import fs from "node:fs";
const require = createRequire("./pw/"); const { chromium } = require("playwright");
const [port, tokenFile, label, want] = process.argv.slice(2);
const base = `http://127.0.0.1:${port}`, tok = JSON.parse(fs.readFileSync(tokenFile)), out = {};
const shot = (p, n) => p.screenshot({ path: `./shots/${label}-${n}.png` }).catch((e) => console.log("no picture", n, e.message.slice(0, 80)));
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1180, height: 1000 }, locale: "en-GB" });
await ctx.addInitScript(([t]) => { localStorage.setItem("hassTokens", t); localStorage.setItem("selectedLanguage", '"en"'); }, [JSON.stringify(tok)]);
const page = await ctx.newPage(); const errors = [];
page.on("pageerror", (e) => errors.push(e.message.slice(0, 200))); page.on("console", (m) => { if (m.type() === "error") errors.push(m.text().slice(0, 200)); });
const ws = (msg) => page.evaluate((m) => document.querySelector("home-assistant").hass.callWS(m).then((r) => r, (e) => ({ refused: e.message || e.code })), msg);
const hass = (f) => page.evaluate(f);
try {
  // the default dashboard first, as after every log-in: Home Assistant now holds its card files
  await page.goto(base + "/", { waitUntil: "load" }); await page.waitForFunction(() => document.querySelector("home-assistant")?.hass?.states, null, { timeout: 90000 }); await page.waitForTimeout(4000);
  out.version = await hass(() => document.querySelector("home-assistant").hass.config.version);
  out.cardBefore = await hass(() => !!customElements.get("heatpump-optimizer-card"));
  out.dashboardsBefore = JSON.stringify(await ws({ type: "lovelace/dashboards/list" }));
  out.pagePathAsDashboard = await ws({ type: "lovelace/dashboards/create", url_path: "heatpump_optimizer", title: "x", mode: "storage" });
  await page.goto(base + "/config/integrations/dashboard/add?domain=heatpump_optimizer"); await page.waitForTimeout(5000);
  const ok = page.getByRole("button", { name: /^(OK|Yes|Add|Submit|Set up)$/i }).first(); if (await ok.count()) { await shot(page, "0-start"); await ok.click().catch(() => {}); }
  const form = page.locator("step-flow-form ha-form").first(); const press = async (name = /^(Submit|Next)$/i) => { await page.getByRole("button", { name }).first().click(); };
  const fill = async (v) => { await form.waitFor({ timeout: 60000 }); await form.evaluate((el, d) => el.dispatchEvent(new CustomEvent("value-changed", { detail: { value: { ...el.data, ...d } }, bubbles: true, composed: true })), v); await page.waitForTimeout(400); };
  await fill({ name: "Heat pump", price_source: "entity", weather_entity: "weather.demo_weather_north" }); await press(); await page.waitForTimeout(2500);
  await fill({ price_entity: "sensor.nordpool_se3" }); await press(); await page.waitForTimeout(3000);
  await shot(page, "1-sensors"); await press(); await page.waitForTimeout(3000); await shot(page, "2-menu");
  await page.getByText("Finish setup now").first().click(); await page.waitForTimeout(2500);
  await shot(page, "3-last-page"); out.lastPage = (await page.locator("step-flow-form").first().innerText().catch(() => "")).slice(0, 2500);
  if (want === "nopage") { await form.evaluate((el) => el.dispatchEvent(new CustomEvent("value-changed", { detail: { value: { ...el.data, card_page: false } }, bubbles: true, composed: true }))); await page.waitForTimeout(400); await shot(page, "3b-unticked"); }
  const t0 = Date.now(); await press(); await page.locator("step-flow-create-entry").first().waitFor({ timeout: 90000 }); out.secondsToClosing = (Date.now() - t0) / 1000; await page.waitForTimeout(1500);
  await shot(page, "4-closing"); out.closing = (await page.locator("step-flow-create-entry").first().innerText()).slice(0, 600);
  out.panel = await hass(() => document.querySelector("home-assistant").hass.panels.heatpump_optimizer || null);
  const plan = () => hass(() => { const s = Object.values(document.querySelector("home-assistant").hass.states).find((x) => x.attributes.plan_kind === "space"); return s ? s.state : null; });
  if (want !== "nopage") {
    await page.locator("step-flow-create-entry a[href*='heatpump_optimizer']").first().click(); await page.waitForTimeout(3000);
    out.url = page.url(); out.cardOnPage = await hass(() => !!customElements.get("heatpump-optimizer-card")); out.planAtFirst = await plan(); await shot(page, "5-page-first"); out.dialogLeft = await page.locator("dialog-data-entry-flow step-flow-create-entry").count();
  }
  for (let i = 0; i < 400; i++) { const s = await plan(); if (s && !["no plan", "unknown", "unavailable"].includes(s)) { out.secondsToPlan = (Date.now() - t0) / 1000; out.plan = s; break; } await page.waitForTimeout(1000); }
  await page.waitForTimeout(3000); await shot(page, "6-page-plan");
  out.steps = await hass(() => { const s = Object.values(document.querySelector("home-assistant").hass.states).find((x) => x.attributes.plan_kind === "space"); return s.attributes.setup_topology.first_steps; });
  out.dashboardsAfter = JSON.stringify(await ws({ type: "lovelace/dashboards/list" })) === out.dashboardsBefore ? "the same as before" : "CHANGED";
  await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(2000); await shot(page, "7-phone");
  out.menuButtonInHa = await hass(() => !!customElements.get("ha-menu-button"));
  await ctx.storageState({ path: `./ha/${label}-browser.json` });
} catch (e) { out.failed = e.message.slice(0, 600); await shot(page, "x-failed"); }
out.errors = [...new Set(errors)].slice(0, 12); console.log(JSON.stringify(out, null, 1)); await browser.close();
