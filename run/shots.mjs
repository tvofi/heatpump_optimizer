// usage: node shots.mjs <worktree> <outdir> [payload.json]
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const [repo, out, payload] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const tests = path.join(repo, "tests");
const src = readFileSync(path.join(tests, "card_browser.mjs"), "utf8");
const planFile = payload || process.env.HPO_PLANDATA ||
  `/tmp/plandata-${createHash("sha256").update(tests).digest("hex").slice(0, 12)}.json`;
const plan = JSON.parse(readFileSync(planFile, "utf8"));
const rig = await import(path.join(tests, "card_rig.mjs"));
// Lift the fixtures out of the harness verbatim (it is a script, not a module).
const grab = (re) => { const m = src.match(re); if (!m) throw new Error(`missing ${re}`); return m[0]; };
const code = [/^const THEMES = \{[\s\S]*?^\};/m, /^const NARRATIVE_ITEMS = \[[\s\S]*?^\];/m,
  /^function pageStates\([\s\S]*?^\}/m, /^function healthPageStates\([\s\S]*?^\}/m,
  /^function processCardStates\([\s\S]*?^\}/m].map(grab).join("\n");
const names = Object.keys(rig);
const F = new Function(...names, "execFileSync", "repo",
  `${code}\nreturn { THEMES, pageStates, healthPageStates, processCardStates };`)(...names.map((n) => rig[n]), execFileSync, repo);
const CARD_SRC = path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * rig.HOUR;
const states = F.pageStates(plan);
const health = F.healthPageStates(states, FROZEN);
const proc = F.processCardStates(plan);
const browser = await chromium.launch();
const report = { shots: {}, clicks: {} };

async function open(theme, vp, width, view, st, origin = false) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, colorScheme: theme, reducedMotion: "reduce" });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  const log = { console: [], pageerror: [] };
  page.on("console", (m) => { if (m.type() === "error") log.console.push(m.text()); });
  page.on("pageerror", (e) => log.pageerror.push(String(e)));
  if (origin) await page.route("http://hpo.test/", (r) => r.fulfill({ contentType: "text/html", body: "" }));
  await page.goto(origin ? "http://hpo.test/" : "about:blank");
  await page.addScriptTag({ path: CARD_SRC });
  await page.evaluate(([css, st, dark, view, width, pad]) => {
    const style = document.createElement("style");
    style.textContent = `html{${css};background:var(--primary-background-color)}` +
      `body{margin:0;padding:${pad}px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
      `ha-card{display:block;background:var(--card-background-color);border-radius:12px;` +
      `border:1px solid var(--divider-color)}heatpump-optimizer-card,heatpump-optimizer-process-card{display:block;width:${width}px}` +
      `*{caret-color:transparent!important}`;
    document.head.appendChild(style);
    const process = view === "process";
    const card = document.createElement(process ? "heatpump-optimizer-process-card" : "heatpump-optimizer-card");
    document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    window.__calls = [];
    window.__nav = [];
    addEventListener("location-changed", () => window.__nav.push("location-changed"));
    const push = history.pushState.bind(history);
    history.pushState = (a, b, p) => { window.__nav.push(`pushState ${p}`); };
    card.hass = { states: st, language: "en", themes: { darkMode: dark },
      callService: async (...a) => { window.__calls.push(["callService", ...a]); return {}; },
      callWS: async (m) => { window.__calls.push(["callWS", m]); return { config_entry_id: "ENTRY" }; } };
    if (process) {
      card.style.cssText = "height:auto";
      card.shadowRoot.querySelector("ha-card").style.cssText = "height:auto;background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:12px";
    } else { card._onCardClick({}); card.dialog.page = view; card._render(); }
    window.__card = card;
  }, [F.THEMES[theme], st, theme === "dark", view, width, width < 500 ? 0 : 16]);
  await page.waitForTimeout(250);
  await page.evaluate(async () => { await document.fonts.ready; const a = window.__card.shadowRoot.activeElement; if (a) a.blur(); });
  return { ctx, page, log };
}

// Grow the viewport until nothing inside the open dialog scrolls vertically.
async function fullHeight(page, vp) {
  let h = vp.height;
  for (let i = 0; i < 4; i++) {
    const extra = await page.evaluate(() => {
      const d = window.__card.shadowRoot.querySelector("dialog[open]");
      if (!d) return 0;
      return Math.max(0, ...[d, ...d.querySelectorAll("*")].filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY) && e.clientHeight > 60)
        .map((e) => e.scrollHeight - e.clientHeight));
    });
    if (extra <= 1) break;
    h += Math.ceil(extra * 1.15) + 4;
    await page.setViewportSize({ width: vp.width, height: h });
    await page.waitForTimeout(250);
  }
  return h;
}

const overflow = (page) => page.evaluate(() => {
  const host = window.__card, root = host.shadowRoot;
  const box = root.querySelector("dialog[open]") || root.querySelector("ha-card");
  const edge = box.getBoundingClientRect().right;
  const out = [];
  for (const [n, e] of [["host", host], ["card", box]]) if (e.scrollWidth > e.clientWidth && e.clientWidth) out.push(`${n} scrollWidth ${e.scrollWidth} > clientWidth ${e.clientWidth}`);
  const name = (e) => e.tagName.toLowerCase() + [...e.classList].map((c) => "." + c).join("");
  const seen = new Set();
  for (const e of box.querySelectorAll("*")) {
    if (e.ownerSVGElement || !e.getClientRects().length || getComputedStyle(e).visibility !== "visible") continue;
    const by = e.getBoundingClientRect().right - edge;
    if (by <= 1) continue;
    let scroll = false;
    for (let p = e.parentElement; p && p !== box; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX)) scroll = true;
    if (scroll) continue;
    const k = `${name(e)} +${Math.round(by)}px`;
    if (!seen.has(k)) { seen.add(k); out.push(k); }
  }
  return out;
});

for (const theme of ["light", "dark"]) for (const [width, vp] of [[375, { width: 375, height: 812 }], [860, { width: 900, height: 900 }]]) {
  for (const view of ["plan", "setup", "savings", "advisor", "health", "process"]) {
    const name = `${view}-${theme}-${width}.png`;
    const { ctx, page, log } = await open(theme, vp, width, view, view === "process" ? proc : view === "health" ? health : states);
    const h = view === "process" ? vp.height : await fullHeight(page, vp);
    const over = await overflow(page);
    const target = view === "process" ? page.locator("heatpump-optimizer-process-card") : page.locator("heatpump-optimizer-card dialog[open]");
    const png = await target.screenshot({ type: "png", animations: "disabled", caret: "hide" });
    writeFileSync(path.join(out, name), png);
    report.shots[name] = { w: png.readUInt32BE(16), h: png.readUInt32BE(20), viewportH: h, overflow: over, ...log };
    await ctx.close();
  }
}

// Clicks, at 860 light. Every first button per distinct action, each on a fresh page.
const vp = { width: 900, height: 900 };
const scen = structuredClone(states);
const sv = scen["sensor.heat_pump_optimizer_plan_monthly_savings"].attributes;
sv.savings_months = sv.savings_months.map((m) => ({ ...m, scenario_savings_sek: 55, scenario_savings_pct: 6, scenario_coverage: 1 }));
sv.scenario_savings = { status: "ok", label: "Nuclear scenario" };
const targets = [];
for (const [view, st, tag] of [["advisor", states, "fixture"], ["health", health, "fixture"], ["setup", states, "fixture"],
  ["savings", states, "fixture"], ["savings", scen, "with-scenario-data"]]) {
  const { ctx, page } = await open("light", vp, 860, view, st);
  const found = await page.evaluate(() => {
    const d = window.__card.shadowRoot.querySelector("dialog[open]");
    const all = [...d.querySelectorAll(".fact-act, [data-scenario-toggle], .asst-apply")];
    const keys = new Set();
    return all.map((b, i) => ({ i, key: b.dataset.act || (b.hasAttribute("data-scenario-toggle") ? "scenario-toggle" : "asst-apply"),
      disabled: b.disabled, text: b.textContent.trim(), row: (b.closest(".fact-inbox-row") || b.parentElement).textContent.replace(/\s+/g, " ").trim().slice(0, 100) }))
      .filter((b) => !keys.has(b.key) && keys.add(b.key));
  });
  await ctx.close();
  if (view === "savings" && !found.length) targets.push({ view, tag, none: true });
  for (const f of found) targets.push({ view, st, tag, ...f });
}
for (const t of targets) {
  const id = `${t.view}/${t.tag}/${t.none ? "no-button" : t.key}`;
  if (t.none) { report.clicks[id] = { present: false }; continue; }
  if (t.disabled) { report.clicks[id] = { button: t.text, disabled: true, note: "not clicked" }; continue; }
  const { ctx, page, log } = await open("light", vp, 860, t.view, t.st, true);
  const text = () => page.evaluate(() => {
    const d = window.__card.shadowRoot.querySelector("dialog[open]");
    if (!d) return null;
    return { page: window.__card.dialog.activePage(), result: [...d.querySelectorAll(".setup-result")].map((e) => e.textContent.trim()).filter(Boolean),
      body: d.innerText.split("\n").map((s) => s.trim()).filter(Boolean) };
  });
  const before = await text();
  await page.evaluate(() => { window.__calls.length = 0; window.__nav.length = 0; });
  await page.locator("heatpump-optimizer-card dialog[open]").locator(".fact-act, [data-scenario-toggle], .asst-apply").nth(t.i).click({ timeout: 3000 });
  await page.waitForTimeout(300);
  const after = await text();
  report.clicks[id] = { button: t.text, row: t.row, calls: await page.evaluate(() => window.__calls), nav: await page.evaluate(() => window.__nav),
    page: after && after.page, result: after && after.result,
    removed: after ? before.body.filter((l) => !after.body.includes(l)).slice(0, 12) : [],
    pressed: await page.evaluate(() => window.__card.shadowRoot.querySelector("dialog[open] [data-scenario-toggle]")?.getAttribute("aria-pressed") ?? null),
    added: after ? after.body.filter((l) => !before.body.includes(l)).slice(0, 12) : ["dialog closed"], ...log };
  await ctx.close();
}
await browser.close();
writeFileSync(path.join(out, "report.json"), JSON.stringify(report, null, 1));
for (const [n, s] of Object.entries(report.shots)) console.log(n, `${s.w}x${s.h}`, "console", s.console.length, "pageerror", s.pageerror.length, "overflow", JSON.stringify(s.overflow));
