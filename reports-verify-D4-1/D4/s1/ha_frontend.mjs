// D4-s1 / D4.M1: the baseline card and its editor inside a real Home Assistant frontend (seat's own instance).
// Metric: per language x viewport x theme, the lane's own counts (text clipped, ink shared, contrast, targets) on the
//   card in Lovelace, and the card editor's real <ha-form>: labels shown, labels in English, text past its box, targets < 24 px.
// Setup: a venv with homeassistant==2026.12.4 and its pinned home-assistant-frontend; an empty config with frontend, http, api,
//   history, lovelace; www/card.js = the card under test; user audit/audit-local-pw made by `hass --script auth`.
// Run: HA_URL=http://127.0.0.1:8123 NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/ha_frontend.mjs [--locale] [--shots dir] [--out f.jsonl]
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x64. Hooks heatpump-optimizer-card.js:HeatpumpOptimizerCardEditor._schema/_upgrade.
import { appendFileSync, readFileSync } from "node:fs"; import { createHash } from "node:crypto"; import { createRequire } from "node:module"; import path from "node:path";
import { planStates, setupSensorStates, qaTopologies, DEFAULT_SPACE } from "../../../../../../tests/card_rig.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");
const opt = (k, d) => { const i = process.argv.indexOf("--" + k); return i < 0 ? d : process.argv[i + 1]; };
const U = process.env.HA_URL || "http://127.0.0.1:8123";
const plan = JSON.parse(readFileSync(process.env.HPO_PLANDATA || `/tmp/plandata-${createHash("sha256").update(path.join(process.cwd(), "tests")).digest("hex").slice(0, 12)}.json`, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600000;
const lane = readFileSync("tests/card_browser.mjs", "utf8");
const a = lane.indexOf("function instrument() {"), instrument = lane.slice(a, lane.indexOf("// ---- the host side", a)).replace(/\n}\n[\s\S]*$/, "\n}")
  .replace("H.measure = ", "Object.assign(H,{targets,textRuns,visible,desc});\n  H.measure = ");
const post = async (p, body, h) => (await fetch(U + p, { method: "POST", headers: h || { "content-type": "application/json" }, body: h && h["content-type"].includes("urlencoded") ? body : JSON.stringify(body) }));
const flow = await (await post("/auth/login_flow", { client_id: U + "/", handler: ["homeassistant", null], redirect_uri: U + "/" })).json();
const step = await (await post("/auth/login_flow/" + flow.flow_id, { client_id: U + "/", username: "audit", password: "audit-local-pw" })).json();
const tok = await (await post("/auth/token", new URLSearchParams({ grant_type: "authorization_code", code: step.result, client_id: U + "/" }), { "content-type": "application/x-www-form-urlencoded" })).json();
const auth = { "content-type": "application/json", authorization: "Bearer " + tok.access_token };
const st = { ...planStates(plan), ...setupSensorStates() }; st[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
for (const [id, s] of Object.entries(st)) { const r = await fetch(`${U}/api/states/${id}`, { method: "POST", headers: auth, body: JSON.stringify(s) }); if (!r.ok) throw new Error(id + " " + r.status); }
const browser = await chromium.launch(); let bad = 0;
const ws = async (page, msgs) => page.evaluate(([u, t, ms]) => new Promise((ok) => { const w = new WebSocket(u.replace("http", "ws") + "/api/websocket"); const res = []; let id = 1;
  w.onmessage = (e) => { const m = JSON.parse(e.data); if (m.type === "auth_required") w.send(JSON.stringify({ type: "auth", access_token: t }));
    else if (m.type === "auth_ok" || m.type === "result") { if (m.type === "result") res.push(m.success ? m.result : m.error); if (res.length === ms.length) { w.close(); ok(res); } else w.send(JSON.stringify({ id: id++, ...ms[res.length] })); } }; }), [U, tok.access_token, msgs]);
const say = (o) => { console.log(JSON.stringify(o)); if (opt("out")) appendFileSync(opt("out"), JSON.stringify(o) + "\n"); };
{ const p = await browser.newPage(); await p.goto(U + "/robots.txt");
  const have = (await ws(p, [{ type: "lovelace/resources" }]))[0];
  const r = await ws(p, [...(have.some?.((x) => x.url.startsWith("/local/card.js")) ? [] : [{ type: "lovelace/resources/create", res_type: "module", url: "/local/card.js" }]),
    { type: "lovelace/config/save", config: { views: [{ title: "Plan", path: "plan", cards: [{ type: "custom:heatpump-optimizer-card" }] }] } }]);
  console.log("setup", JSON.stringify(r).slice(0, 200));
  // HA 2026.12 asks once to confirm a new http: section; its dialog would cover the page.
  await p.evaluate(([t, u]) => localStorage.setItem("hassTokens", JSON.stringify({ ...t, hassUrl: u, clientId: u + "/", expires: 4e12 })), [tok, U]);
  await p.goto(U + "/lovelace/plan"); const ok = p.getByRole("button", { name: "Confirm" }); try { await ok.click({ timeout: 12000 }); await p.waitForTimeout(800); console.log("http config confirmed"); } catch (e) { console.log("no http dialog"); }
  await p.close(); }
if (process.argv.includes("--locale")) {
  // Null control for copy.mjs: HA's own entities card beside ours, with the user's number and time format set in the profile.
  for (const [id, b] of [["sensor.audit_price", { state: "0.95", attributes: { unit_of_measurement: "SEK/kWh", state_class: "measurement", friendly_name: "P" } }], ["sensor.audit_time", { state: new Date(FROZEN + 7 * 3600000).toISOString(), attributes: { device_class: "timestamp", friendly_name: "T" } }]]) await fetch(`${U}/api/states/${id}`, { method: "POST", headers: auth, body: JSON.stringify(b) });
  const p0 = await browser.newPage(); await p0.goto(U + "/robots.txt");
  await ws(p0, [{ type: "lovelace/config/save", config: { views: [{ title: "Plan", path: "plan", cards: [{ type: "entities", entities: ["sensor.audit_price", { entity: "sensor.audit_time", format: "time" }] }, { type: "custom:heatpump-optimizer-card" }] }] } }]);
  for (const [lang, tf] of [["da", "24"], ["de", "24"], ["fi", "24"], ["nb", "24"], ["sv", "24"], ["en", "24"], ["en", "12"]]) {
    await ws(p0, [{ type: "frontend/set_user_data", key: "language", value: { language: lang, number_format: "language", time_format: tf, date_format: "language", time_zone: "local", first_weekday: "language" } }]);
    const ctx = await browser.newContext({ viewport: { width: 768, height: 1024 } });
    await ctx.addInitScript(([k, u, l]) => { localStorage.setItem("hassTokens", JSON.stringify({ ...k, hassUrl: u, clientId: u + "/", expires: 4e12 })); localStorage.setItem("selectedLanguage", JSON.stringify(l)); }, [tok, U, lang]);
    await ctx.clock.setFixedTime(FROZEN); const p = await ctx.newPage(); await p.goto(U + "/lovelace/plan"); await p.locator("heatpump-optimizer-card").first().waitFor({ state: "attached", timeout: 30000 }); await p.waitForTimeout(1200);
    const r = await p.evaluate(() => { const g = (r0, n, out) => { for (const e of r0.querySelectorAll("*")) { if (e.localName === n) out.push(e); if (e.shadowRoot) g(e.shadowRoot, n, out); } return out; };
      const txt = (r0, out) => { for (const n of r0.childNodes) { if (n.nodeType === 3 && n.textContent.trim()) out.push(n.textContent.trim()); else if (n.nodeType === 1 && !["STYLE", "SCRIPT"].includes(n.tagName)) { if (n.shadowRoot) txt(n.shadowRoot, out); txt(n, out); } } return out; };
      const c = g(document, "heatpump-optimizer-card", [])[0], e = g(document, "hui-entities-card", [])[0];
      return { locale: c._hass.locale, ours: txt(c.shadowRoot, []).filter((t) => /\d[.,]\d|\d:\d\d/.test(t)).slice(0, 14), ha: txt(e.shadowRoot, []).filter((t) => /\d/.test(t)) }; });
    console.log(JSON.stringify({ lang, tf, ...r }));
    console.log(`RESULT ha_${lang}_${tf}_card_dot_decimals=${r.ours.filter((t) => /\d\.\d/.test(t)).length} count`); console.log(`RESULT ha_${lang}_${tf}_native_dot_decimals=${r.ha.filter((t) => /\d\.\d/.test(t)).length} count`);
    console.log(`RESULT ha_${lang}_${tf}_card_ampm=${r.ours.filter((t) => /[AP]M/.test(t)).length} count`); console.log(`RESULT ha_${lang}_${tf}_native_ampm=${r.ha.filter((t) => /[AP]M/.test(t)).length} count`);
    if (opt("shots")) await p.screenshot({ path: `${opt("shots")}/loc_${lang}_${tf}.png` }); await ctx.close();
  }
  await browser.close(); process.exit(0);
}
for (const [w, h] of [[375, 812], [768, 1024], [1280, 800]].filter((v) => !opt("vps") || opt("vps").split(",").includes(String(v[0])))) for (const dark of [false, true]) for (const lang of (opt("langs") || "da,de,en,fi,nb,sv").split(",")) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, colorScheme: dark ? "dark" : "light", deviceScaleFactor: 2 });
  await ctx.addInitScript(([t, u, l]) => { localStorage.setItem("hassTokens", JSON.stringify({ ...t, hassUrl: u, clientId: u + "/", expires: 4e12 })); localStorage.setItem("selectedLanguage", JSON.stringify(l)); }, [tok, U, lang]);
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage(); const errs = [];
  page.on("pageerror", (e) => errs.push(String(e.message).slice(0, 160))); page.on("console", (m) => { if (m.type() === "error" && /heatpump|card\.js/.test(m.text() + (m.location().url || ""))) errs.push(m.text().slice(0, 160)); });
  const rec = { lang, w, dark };
  try {
    await page.goto(U + "/lovelace/plan", { waitUntil: "domcontentloaded" });
    const card = page.locator("heatpump-optimizer-card").first(); await card.waitFor({ state: "attached", timeout: 30000 }); await page.waitForTimeout(700);
    if (opt("shots")) await page.screenshot({ path: `${opt("shots")}/ha_${lang}_${w}_${dark ? "dark" : "light"}.png` });
    const deepFind = `(()=>{const f=(r)=>{for(const e of r.querySelectorAll("*")){if(e.localName==="heatpump-optimizer-card")return e;if(e.shadowRoot){const x=f(e.shadowRoot);if(x)return x;}}return null;};return f(document);})()`;
    await page.addScriptTag({ content: `(${instrument.replace('document.querySelector("heatpump-optimizer-card")', deepFind)})();` });
    rec.card = await page.evaluate((find) => { const H = window.__p9, m = H.measure(false), c = eval(find); return { lang: c._hass.language, runs: m.runs, targets: H.targets().length, contrast: m.contrast, overflow: m.overflow, small: m.small, box: c.getBoundingClientRect().width, unknown: m.unknownColour }; }, deepFind);
    await page.evaluate((find) => eval(find)._onCardClick({}), deepFind); await page.waitForTimeout(250);
    rec.dialog = await page.evaluate(() => { const H = window.__p9, m = H.measure(false); return { runs: m.runs, targets: H.targets().length, contrast: m.contrast, overflow: m.overflow, small: m.small }; });
    if (opt("shots")) await page.screenshot({ path: `${opt("shots")}/dlg_${lang}_${w}_${dark ? "dark" : "light"}.png` });
    await page.evaluate((find) => eval(find).dialog.close(), deepFind);
    // The editor: HA's own card editor dialog loads ha-form and its selectors; the edit-mode URL opens it the way a user does.
    await page.goto(U + "/lovelace/plan?edit=1", { waitUntil: "domcontentloaded" }); await card.waitFor({ state: "attached", timeout: 30000 }); await page.waitForTimeout(700);
    rec.editor = await page.evaluate(async (find) => { const c = eval(find), hass = c._hass || c.hass;
      const helpers = await window.loadCardHelpers(); const ent = await helpers.createCardElement({ type: "entities", entities: [] }); await ent.constructor.getConfigElement();
      const host = document.createElement("div"); host.id = "edhost"; host.style.cssText = "position:fixed;inset:0;overflow:auto;padding:16px;z-index:99999;background:var(--card-background-color)";
      const e = c.constructor.getConfigElement ? await c.constructor.getConfigElement() : document.createElement("heatpump-optimizer-card-editor");
      e.setConfig({ type: "custom:heatpump-optimizer-card", hours: 12, series: { solar: false } }); e.hass = hass;
      (document.querySelector("home-assistant").shadowRoot || document.body).appendChild(host); host.appendChild(e);
      await new Promise((r) => setTimeout(r, 1200)); const out = { defined: !!customElements.get("ha-form"), text: [], small: [], past: [], fields: 0 };
      const f = e._form; const panel = [...f.shadowRoot.querySelectorAll("*")].find((x) => x.localName.includes("expandable")); if (panel) { const ep = panel.shadowRoot && panel.shadowRoot.querySelector("ha-expansion-panel"); if (ep) ep.expanded = true; await new Promise((r) => setTimeout(r, 500)); }
      const walk = (r, g) => { for (const x of r.querySelectorAll("*")) { g(x); if (x.shadowRoot) walk(x.shadowRoot, g); } };
      walk(e, (x) => { const cs = getComputedStyle(x), b = x.getBoundingClientRect(); if (!b.width || !b.height || cs.visibility === "hidden") return;
        if (x.localName.startsWith("ha-selector-")) out.fields++;
        for (const n of x.childNodes) if (n.nodeType === 3 && n.textContent.trim() && !["STYLE", "SCRIPT"].includes(x.tagName)) { const t = n.textContent.trim(); const rg = document.createRange(); rg.selectNodeContents(n); const q = rg.getBoundingClientRect(); if (q.width < 1) continue; out.text.push(t);
          if (q.right > innerWidth + 0.5) out.past.push(`page "${t.slice(0, 40)}" ${(q.right - innerWidth).toFixed(1)}`);
          for (let p = x; p; p = p.parentElement || (p.getRootNode().host ?? null)) { const o = getComputedStyle(p); if (o.overflowX === "hidden" || o.overflowX === "clip" || o.textOverflow === "ellipsis") { const z = p.getBoundingClientRect(); if (q.right - z.right > 0.5) out.past.push(`clip ${p.localName} "${t.slice(0, 60)}" ${(q.right - z.right).toFixed(1)}`); break; } if (p === e) break; } }
        if (x.matches("button,input,[role=button],[role=switch],[role=combobox]") && Math.min(b.width, b.height) < 23.95) out.small.push(`${x.localName} ${b.width.toFixed(0)}x${b.height.toFixed(0)}`); });
      out.labels = f.schema.flatMap((s) => s.schema ? [s, ...s.schema] : [s]).map((s) => [s.name, f.computeLabel(s), f.computeHelper(s) || null]);
      out.unshown = out.labels.filter(([, l]) => !out.text.some((t) => t.includes(l))).map(([n]) => n);
      return out; }, deepFind);
    if (opt("shots")) await page.screenshot({ path: `${opt("shots")}/ed_${lang}_${w}_${dark ? "dark" : "light"}.png` });
  } catch (e) { rec.threw = String(e.message || e).slice(0, 400); bad++; if (opt("shots")) await page.screenshot({ path: `${opt("shots")}/err_${lang}_${w}.png` }).catch(() => {}); }
  rec.errs = errs; say(rec); await ctx.close();
}
await browser.close(); console.log(`RESULT threw=${bad} count`);
