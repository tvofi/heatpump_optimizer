// page.mjs <port> <token file> <label> : the page in use, after a first setup in this Home Assistant
import { createRequire } from "node:module"; import fs from "node:fs";
const require = createRequire("LAB/pw/"); const { chromium } = require("playwright");
const [port, tokenFile, label] = process.argv.slice(2); const base = `http://127.0.0.1:${port}`, out = {};
const shot = (p, n) => p.screenshot({ path: `LAB/shots/${label}-${n}.png` }).catch(() => {});
const browser = await chromium.launch();
const open = async (tokens, size) => {
  const ctx = await browser.newContext({ viewport: size, locale: "en-GB", hasTouch: size.width < 500 });
  await ctx.addInitScript(([t]) => {
    localStorage.setItem("hassTokens", t); localStorage.setItem("selectedLanguage", '"en"');
    window.find = (tag, n = document.querySelector("home-assistant")) => { if (!n) return null; if (n.tagName === tag) return n; for (const c of [...(n.shadowRoot ? n.shadowRoot.children : []), ...n.children]) { const r = find(tag, c); if (r) return r; } return null; };
    window.deep = (n) => { if (!n) return ""; if (n.nodeType === 3) return n.textContent; if (n.nodeType !== 1 && n.nodeType !== 11) return ""; if (/^(STYLE|SCRIPT|SVG|HA-SVG-ICON)$/i.test(n.tagName || "")) return ""; if (n.tagName === "SLOT") { const a = n.assignedNodes({ flatten: true }); if (a.length) return a.map(deep).join(" "); } return [...(n.shadowRoot ? n.shadowRoot.childNodes : n.childNodes)].map(deep).join(" ").replace(/\s+/g, " "); };
  }, [JSON.stringify(tokens)]);
  const page = await ctx.newPage(); page.missing = []; page.on("response", (r) => { if (r.status() >= 400) page.missing.push(r.status() + " " + r.url().replace(base, "").slice(0, 90)); }); page.errors = []; page.on("pageerror", (e) => page.errors.push(e.message.slice(0, 160)));
  await page.goto(base + "/heatpump_optimizer", { waitUntil: "load" }); return page;
};
const ready = (p) => p.waitForFunction(() => find("HEATPUMP-OPTIMIZER-PAGE")?.shadowRoot?.querySelector("heatpump-optimizer-card")?.shadowRoot?.querySelector("ha-card, .card"), null, { timeout: 60000 }).then(() => p.waitForTimeout(2500));
const tok = JSON.parse(fs.readFileSync(tokenFile)); const inCard = (p, f, a) => p.evaluate(f, a);
const step = async (name, f) => { try { out[name] = await f(); } catch (e) { out[name] = "FAILED " + e.message.slice(0, 200); } };
const box = (p) => p.evaluate(() => { const c = find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot.querySelector(".first-steps"); return c ? deep(c).trim() : null; });
try {
  const p = await open(tok, { width: 1180, height: 1000 }); await ready(p);
  await step("words", () => p.evaluate(() => deep(find("HEATPUMP-OPTIMIZER-PAGE")).slice(0, 1100)));
  await step("box", () => box(p));
  await step("boxPlace", () => p.evaluate(() => { const c = find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot, b = c.querySelector(".first-steps")?.getBoundingClientRect(), a = c.querySelector("ha-card, .card").getBoundingClientRect(); return { box: b && [Math.round(b.top), Math.round(b.height)], card: [Math.round(a.top), Math.round(a.height)] }; }));
  await step("sidebar", () => p.evaluate(() => { const s = find("HA-SIDEBAR"); return [...s.shadowRoot.querySelectorAll("[href*='heatpump_optimizer'], [data-panel='heatpump_optimizer']")].map((x) => deep(x).trim() + " " + (x.getAttribute("href") || x.href || "")); }));
  await shot(p, "p1-wide");
  await step("hide", async () => { await p.evaluate(() => find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot.querySelector("[data-steps-hide]").click()); await p.waitForTimeout(800); const now = await box(p); await p.reload(); await ready(p); return { afterPress: now, afterReload: await box(p) }; });
  await p.evaluate(() => localStorage.removeItem("hpo-first-steps-hidden")); await p.reload(); await ready(p);
  // Assign each step in turn, with the picker that is there today, until the box is gone
  await step("assign", async () => { const seen = []; for (const want of ["sensor.living_room", "sensor.garden", "sensor.hot_water_tank"]) {
      const left = await p.evaluate(() => { const c = find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot, b = c.querySelector("[data-step-key]"); if (b) b.click(); return b && b.dataset.stepKey; });
      if (!left) { seen.push("no step left"); break; }
      await p.waitForTimeout(1500);
      const picked = await p.evaluate((w) => { const all = (n, hit = []) => { for (const c of [...(n.shadowRoot ? n.shadowRoot.querySelectorAll("*") : []), ...n.querySelectorAll("*")]) { if (c.classList?.contains("setup-picker")) hit.push(c); if (c.shadowRoot) all(c, hit); } return hit; }; const k = all(document.querySelector("home-assistant")).pop(); if (!k) return "no picker"; const sel = k.querySelector(".sp-select"); sel.value = w; sel.dispatchEvent(new Event("change", { bubbles: true })); k.querySelector(".sp-save").click(); return sel.value; }, want);
      await p.waitForTimeout(9000); await p.keyboard.press("Escape"); await p.waitForTimeout(700);
      for (let i = 0; i < 40; i++) { const t = await p.evaluate(() => { const s = Object.values(document.querySelector("home-assistant").hass.states).find((x) => x.attributes.plan_kind === "space"); return !!(s && s.attributes.setup_topology); }); if (t) break; await p.waitForTimeout(500); }
      await p.waitForTimeout(1200); seen.push({ step: left, picked, rows: await p.evaluate(() => [...find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot.querySelectorAll(".first-steps [data-step]")].map((r) => (r.dataset.done === "true" ? "done " : "") + r.dataset.step.replace("_entity", ""))) }); }
    return seen; });
  await p.reload(); await ready(p);
  // the integration reloads while the page stands open
  await step("reloadWhileOpen", async () => { const id = (await p.evaluate(() => document.querySelector("home-assistant").hass.callWS({ type: "config_entries/get", domain: "heatpump_optimizer" })))[0].entry_id; await p.evaluate((i) => document.querySelector("home-assistant").hass.callApi("POST", `config/config_entries/entry/${i}/reload`), id); await p.waitForTimeout(6000); return { url: p.url().replace(base, ""), card: await p.evaluate(() => !!find("HEATPUMP-OPTIMIZER-PAGE")?.shadowRoot?.querySelector("heatpump-optimizer-card")?.shadowRoot?.querySelector("ha-card, .card")), box: (await box(p) || "").slice(0, 60) }; });
  out.missing = [...new Set(p.missing)]; out.pageErrors = p.errors;
  const f = await open(tok, { width: 390, height: 844 }); await ready(f); await shot(f, "p3-phone");
  await step("phone", () => f.evaluate(() => { const P = find("HEATPUMP-OPTIMIZER-PAGE"), b = P.shadowRoot.querySelector("header button"), r = b.getBoundingClientRect(); return { menuButton: !b.hidden && [Math.round(r.width), Math.round(r.height)], name: b.getAttribute("aria-label"), overflow: P.scrollWidth - innerWidth, wide: document.documentElement.scrollWidth - innerWidth, haMenuButton: !!customElements.get("ha-menu-button") }; }));
  await step("phoneMenu", async () => { const was = await f.evaluate(() => !!find("HA-DRAWER")?.open); await f.evaluate(() => find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("header button").click()); await f.waitForTimeout(900); return { before: was, after: await f.evaluate(() => !!find("HA-DRAWER")?.open) }; });
} catch (e) { out.failed = e.message.slice(0, 400); }
console.log(JSON.stringify(out, null, 1)); await browser.close();
