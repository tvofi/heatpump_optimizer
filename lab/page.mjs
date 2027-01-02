// page.mjs <port> <token file> <label> : the page in use, after a first setup in this Home Assistant
import { createRequire } from "node:module"; import fs from "node:fs";
const require = createRequire("./pw/"); const { chromium } = require("playwright");
const [port, tokenFile, label] = process.argv.slice(2); const base = `http://127.0.0.1:${port}`, out = {};
const shot = (p, n) => p.screenshot({ path: `./shots/${label}-${n}.png` }).catch(() => {});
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
  // Assign from the first step: the picker that is there today
  await step("assign", async () => { await p.evaluate(() => find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot.querySelector("[data-step-key]").click()); await p.waitForTimeout(2500); await shot(p, "p2-assign");
    return p.evaluate(() => { const walk = (n, hit = []) => { if (!n) return hit; if (n.nodeType === 1 && /dialog/i.test(n.tagName + " " + (n.getAttribute?.("role") || ""))) hit.push(n); for (const c of [...(n.shadowRoot ? n.shadowRoot.children : []), ...(n.children || [])]) walk(c, hit); return hit; }; const d = walk(document.body).filter((x) => x.getBoundingClientRect().width > 50).pop(); return d ? deep(d).slice(0, 700) : "no dialog"; }); });
  await p.reload(); await ready(p);
  // the integration reloads while the page stands open
  await step("reloadWhileOpen", async () => { const id = (await p.evaluate(() => document.querySelector("home-assistant").hass.callWS({ type: "config_entries/get", domain: "heatpump_optimizer" })))[0].entry_id; await p.evaluate((i) => document.querySelector("home-assistant").hass.callApi("POST", `config/config_entries/entry/${i}/reload`), id); await p.waitForTimeout(6000); return { url: p.url().replace(base, ""), card: await p.evaluate(() => !!find("HEATPUMP-OPTIMIZER-PAGE")?.shadowRoot?.querySelector("heatpump-optimizer-card")?.shadowRoot?.querySelector("ha-card, .card")), box: (await box(p) || "").slice(0, 60) }; });
  await step("hide", async () => { await p.evaluate(() => find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("heatpump-optimizer-card").shadowRoot.querySelector("[data-steps-hide]").click()); await p.waitForTimeout(800); const now = await box(p); await p.reload(); await ready(p); return { afterPress: now, afterReload: await box(p) }; });
  out.missing = [...new Set(p.missing)]; out.pageErrors = p.errors;
  const f = await open(tok, { width: 390, height: 844 }); await ready(f); await shot(f, "p3-phone");
  await step("phone", () => f.evaluate(() => { const P = find("HEATPUMP-OPTIMIZER-PAGE"), b = P.shadowRoot.querySelector("header button"), r = b.getBoundingClientRect(); return { menuButton: !b.hidden && [Math.round(r.width), Math.round(r.height)], name: b.getAttribute("aria-label"), overflow: P.scrollWidth - innerWidth, wide: document.documentElement.scrollWidth - innerWidth, haMenuButton: !!customElements.get("ha-menu-button") }; }));
  await step("phoneMenu", async () => { const was = await f.evaluate(() => !!find("HA-DRAWER")?.open); await f.evaluate(() => find("HEATPUMP-OPTIMIZER-PAGE").shadowRoot.querySelector("header button").click()); await f.waitForTimeout(900); return { before: was, after: await f.evaluate(() => !!find("HA-DRAWER")?.open) }; });
} catch (e) { out.failed = e.message.slice(0, 400); }
console.log(JSON.stringify(out, null, 1)); await browser.close();
