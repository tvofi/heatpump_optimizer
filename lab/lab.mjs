// lab.mjs <port> <token file> <label> <page|nopage> : a new home set up through Home Assistant's own pages
import { createRequire } from "node:module"; import fs from "node:fs";
const require = createRequire("LAB/pw/"); const { chromium } = require("playwright");
const [port, tokenFile, label, want] = process.argv.slice(2);
const base = `http://127.0.0.1:${port}`, tok = JSON.parse(fs.readFileSync(tokenFile)), out = {};
const shot = (p, n) => p.screenshot({ path: `LAB/shots/${label}-${n}.png` }).catch((e) => console.log("no picture", n, e.message.slice(0, 80)));
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1180, height: 1000 }, locale: "en-GB" });
await ctx.addInitScript(([t]) => {
  localStorage.setItem("hassTokens", t); localStorage.setItem("selectedLanguage", '"en"');
  window.deep = (n, skip = /^(STYLE|SCRIPT|SVG|HA-SVG-ICON)$/i) => { // the words a person sees, through shadow roots and slots
    if (!n) return ""; if (n.nodeType === 3) return n.textContent; if (n.nodeType !== 1 && n.nodeType !== 11) return ""; if (n.nodeType === 1 && skip.test(n.tagName)) return "";
    if (n.tagName === "SLOT") { const a = n.assignedNodes({ flatten: true }); if (a.length) return a.map((c) => deep(c)).join(" "); }
    const kids = n.shadowRoot ? n.shadowRoot.childNodes : n.childNodes; let t = [...kids].map((c) => deep(c)).join(" ");
    return t.replace(/\s+/g, " "); };
  window.dlg = () => document.querySelector("home-assistant")?.shadowRoot?.querySelector("dialog-data-entry-flow");
  window.stepNow = () => { const s = dlg()?._step; return s ? { type: s.type, step_id: s.step_id, flow: s.flow_id, reason: s.reason, errors: s.errors, keys: (s.data_schema || []).flatMap((r) => r.schema ? r.schema.map((q) => q.name) : [r.name]) } : null; };
}, [JSON.stringify(tok)]);
const page = await ctx.newPage(); const errors = [];
page.on("pageerror", (e) => errors.push(e.message.slice(0, 200))); page.on("console", (m) => { if (m.type() === "error") errors.push(m.text().slice(0, 200)); });
const ws = (msg) => page.evaluate((m) => document.querySelector("home-assistant").hass.callWS(m).then((r) => r, (e) => ({ refused: e.message || e.code })), msg);
const hass = (f, a) => page.evaluate(f, a), now = () => hass(() => stepNow());
const until = async (test, arg, ms = 60000) => { await page.waitForFunction(test, arg, { timeout: ms, polling: 100 }); };
const words = () => hass(() => deep(dlg()));
const clicks = { n: 0 }; const press = async (name) => { clicks.n++; await page.getByRole("button", { name }).first().click({ timeout: 15000 }); };
const fill = async (v) => { const form = page.locator("step-flow-form ha-form").first(); await form.waitFor({ timeout: 60000 }); await form.evaluate((el, d) => el.dispatchEvent(new CustomEvent("value-changed", { detail: { value: { ...el.data, ...d } }, bubbles: true, composed: true })), v); await page.waitForTimeout(300); };
const at = async (id) => { await until((i) => { const s = stepNow(); return s && (s.step_id === i || s.type === i || s.type === "abort" || (s.errors && Object.keys(s.errors).length)); }, id); const s = await now(); (out.steps_walked ||= []).push(s.step_id || s.type); if (s.step_id !== id && s.type !== id) throw new Error("wanted " + id + ", stands at " + JSON.stringify(s)); await page.waitForTimeout(900); return s; };
try {
  // the default dashboard first, as after every log-in: Home Assistant now holds its card files
  await page.goto(base + "/", { waitUntil: "load" }); await until(() => document.querySelector("home-assistant")?.hass?.states, null, 90000); await page.waitForTimeout(3000);
  out.version = await hass(() => document.querySelector("home-assistant").hass.config.version);
  out.cardBefore = await hass(() => !!customElements.get("heatpump-optimizer-card"));
  out.dashboardsBefore = JSON.stringify(await ws({ type: "lovelace/dashboards/list" }));
  out.pagePathAsDashboard = await ws({ type: "lovelace/dashboards/create", url_path: "heatpump_optimizer", title: "x", mode: "storage" });
  if (process.env.SAME_VISIT) { // as a person goes: a dashboard first, then the settings, in one page load
    await page.evaluate(() => { history.pushState(null, "", "/lovelace/0"); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }); await page.waitForTimeout(5000);
    await page.evaluate(() => { history.pushState(null, "", "/config/integrations/dashboard/add?domain=heatpump_optimizer"); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); });
  } else await page.goto(base + "/config/integrations/dashboard/add?domain=heatpump_optimizer");
  await page.waitForTimeout(3500);
  const ok = page.getByRole("button", { name: /^(OK|Yes|Add|Submit|Set up)$/i }).first(); if (!(await now()) && (await ok.count())) { await shot(page, "0-start"); await ok.click().catch(() => {}); }
  await at("user"); await fill({ name: "Heat pump", price_source: "entity", weather_entity: "weather.demo_weather_north" }); await press(/^(Submit|Next)$/i);
  await until(() => { const s = stepNow(); return s && s.step_id !== "user"; }); out.second = await now();
  if (out.second.keys.includes("price_entity")) { await fill({ price_entity: "sensor.nordpool_se3" }); await press(/^(Submit|Next)$/i); }
  await at("user_sensors"); await shot(page, "1-sensors"); out.sensorsPage = (await words()).slice(0, 1800); await press(/^(Submit|Next)$/i);
  await at("menu"); await shot(page, "2-menu"); out.menu = (await words()).slice(0, 900);
  clicks.n = 0; await page.locator("step-flow-menu").getByText("Finish setup now", { exact: true }).last().click({ timeout: 15000 }); await at("setup_overview");
  await shot(page, "3-last-page"); out.lastPage = (await words()).slice(0, 3800);
  out.lastPageShape = await hass(() => { const f = dlg().shadowRoot.querySelector("step-flow-form"), d = f.shadowRoot.querySelector(".content") || f.shadowRoot.firstElementChild, form = f.shadowRoot.querySelector("ha-form"); const r = (e) => { const b = e?.getBoundingClientRect(); return b ? [Math.round(b.top), Math.round(b.bottom), Math.round(b.width)] : null; }; return { window: innerHeight, page: r(f), text: r(d), box: r(form) }; });
  if (want === "nopage") { await fill({ card_page: false }); await shot(page, "3b-unticked"); }
  const t0 = Date.now(); await press(/^(Submit|Next|Finish)$/i); await at("create_entry"); out.secondsToClosing = (Date.now() - t0 - 900) / 1000;
  await shot(page, "4-closing"); out.closing = (await words()).slice(0, 900);
  out.panel = await hass(() => document.querySelector("home-assistant").hass.panels.heatpump_optimizer || null);
  const plan = () => hass(() => { const s = Object.values(document.querySelector("home-assistant").hass.states).find((x) => x.attributes.plan_kind === "space"); return s ? s.state : null; });
  if (want !== "nopage") {
    const link = page.locator("step-flow-create-entry a[href*='heatpump_optimizer']").first(); out.linkBox = await link.boundingBox(); clicks.n++; await link.click(); await page.waitForTimeout(2500);
    out.url = page.url(); out.cardOnPage = await hass(() => !!customElements.get("heatpump-optimizer-card")); out.planAtFirst = await plan(); await shot(page, "5-page-first"); out.dialogLeft = await hass(() => !!dlg()?._step || null); out.clicksFromLastPage = clicks.n;
    out.pageWordsFirst = (await hass(() => { const f = (n) => { if (!n) return null; if (n.tagName === "HEATPUMP-OPTIMIZER-PAGE") return n; for (const c of [...(n.shadowRoot ? n.shadowRoot.children : []), ...n.children]) { const r = f(c); if (r) return r; } return null; }; return deep(f(document.querySelector("home-assistant"))); })).slice(0, 1500);
  }
  else { // what the other way would meet: a dashboard made in the same visit, in Home Assistant's own way
    out.made = [await ws({ type: "lovelace/dashboards/create", url_path: "heat-pump", title: "Heat pump", mode: "storage", show_in_sidebar: true, require_admin: false }), await ws({ type: "lovelace/config/save", url_path: "heat-pump", config: { views: [{ title: "Heat pump", cards: [{ type: "custom:heatpump-optimizer-card" }] }] } })].map((r) => JSON.stringify(r)?.slice(0, 120));
    const open = async () => { await page.waitForTimeout(6000); return page.evaluate(() => { const f = (n) => { if (!n) return null; if (n.tagName === "HA-PANEL-LOVELACE") return n; for (const c of [...(n.shadowRoot ? n.shadowRoot.children : []), ...n.children]) { const r = f(c); if (r) return r; } return null; }; return deep(f(document.querySelector("home-assistant"))).slice(0, 260); }); };
    await page.evaluate(() => { dlg()?.closeDialog?.(); history.pushState(null, "", "/heat-pump/0"); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }); out.dashboardSameVisit = await open(); await shot(page, "5-dashboard");
    await page.reload(); out.dashboardAfterReload = await open();
  }
  for (let i = 0; i < 180; i++) { const s = await plan(); if (s && !["no plan", "unknown", "unavailable"].includes(s)) { out.secondsToPlan = (Date.now() - t0) / 1000; out.plan = s; break; } await page.waitForTimeout(1000); }
  await page.waitForTimeout(3000); await shot(page, "6-page-plan");
  out.steps = await hass(() => { const s = Object.values(document.querySelector("home-assistant").hass.states).find((x) => x.attributes.plan_kind === "space"); return s?.attributes.setup_topology?.first_steps; });
  out.dashboardsAfter = JSON.stringify(await ws({ type: "lovelace/dashboards/list" })) === out.dashboardsBefore ? "the same as before" : "CHANGED";
  await ctx.storageState({ path: `LAB/ha/${label}-browser.json` });
} catch (e) { out.failed = e.message.slice(0, 600); out.failedAt = await now().catch(() => null); out.failedWords = (await words().catch(() => "")).slice(0, 900); await shot(page, "x-failed"); }
out.errors = [...new Set(errors)].slice(0, 12); console.log(JSON.stringify(out, null, 1)); await browser.close();
