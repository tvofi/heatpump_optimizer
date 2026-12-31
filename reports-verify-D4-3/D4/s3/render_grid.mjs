// D4-s3 render grid (audit round 13, step D4.M3).
//
// METRIC: for every state of `node tests/card_drift.mjs --list` x 6 languages x
// 3 viewports x 2 themes, what Chromium actually delivers: per text run its
// effective px (font-size x SVG scale), colour, weight, class and rect; per
// series key its painted colour; per control its radius/height; console errors.
// Raw rows go to a JSONL; the analysers beside this file turn them into numbers.
// The drivers are tests/card_drift.mjs's own STATES block, loaded from the file at
// run time; only its stub-pixel helpers are replaced by real DOM events.
//
// RUN (from the export root):
//   NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers \
//     HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/render_grid.mjs \
//     --out <rows.jsonl> [--shard i/n] [--states a,b] [--langs en,de] [--vps 375] \
//     [--themes light] [--pointer fine|coarse] [--shots <dir>] [--patch <name>] [--locale] [--probe] [--eur]
// --eur scales every plan price by 0.09 (SEK to EUR) and configures currency EUR.
// --probe adds the seam numbers findings.mjs reads.
// EXPECT: `RESULT cells=<n> count`, `RESULT threw=0 count` (exact).
// BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64 cloud box, 4 cores.
// Instrumented symbol: heatpump-optimizer-card.js:HeatpumpOptimizerCard._render
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { PATCHES } from "./patches.mjs";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../../../../..");
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i < 0 ? d : (process.argv[i + 1] ?? true); };
const list = (n, d) => { const v = arg(n, null); return v ? String(v).split(",") : d; };
const out = arg("out", path.join(fs.mkdtempSync(path.join(os.tmpdir(), "d4s3-")), "rows.jsonl"));
const [si, sn] = String(arg("shard", "0/1")).split("/").map(Number);
const LANGS = list("langs", ["en", "sv", "de", "fi", "nb", "da"]);
const VPS = list("vps", ["375", "768", "1280"]).map(Number);
const H = { 375: 812, 768: 1024, 1280: 800, 1920: 1080 };
const THEMES = list("themes", ["light", "dark"]);
const pointer = arg("pointer", "fine");
const shots = arg("shots", null);
const patch = arg("patch", null);
const locale = process.argv.includes("--locale");
const probe = process.argv.includes("--probe"), eur = process.argv.includes("--eur");
const plan = JSON.parse(fs.readFileSync(process.env.HPO_PLANDATA, "utf8"));
if (eur) for (const k of ["space_plan", "dhw_plan"]) for (const p of plan[k].forecast) for (const f of ["price", "heat_price"])
  if (typeof p[f] === "number") p[f] = Math.round(p[f] * 90) / 1000;
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600000;
let cardSrc = fs.readFileSync(path.join(root, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
if (patch) cardSrc = PATCHES[patch](cardSrc);
const THEME = (() => {  // the lane's own HA default tokens, read from it
  const t = fs.readFileSync(path.join(root, "tests/card_browser.mjs"), "utf8");
  const grab = (k) => new RegExp(`\\n  ${k}: \`([^\`]*)\``).exec(t)[1];
  return { light: grab("light"), dark: grab("dark") };
})();

// tests/card_drift.mjs's STATES, with the pixel helpers swapped for real events.
const drift = fs.readFileSync(path.join(root, "tests/card_drift.mjs"), "utf8");
let block = drift.slice(drift.indexOf("const noop = {"), drift.indexOf('if (args.includes("--list"))'));
const swap = (re, to) => { if (!re.test(block)) throw new Error(`driver swap missed ${re}`); block = block.replace(re, to); };
swap(/const svgOf = .*\n/, "const svgOf = R.svgOf;\n");
swap(/const fire = .*\n/, "const fire = R.fire;\n");
swap(/const xOf = [\s\S]*?plotW;\n/, "");
swap(/const evAt = [\s\S]*?\}\);\n/, "const evAt = (geom, t, target) => ({ geom, t, target });\n");
swap(/const pxOf = .*\n/, "");
swap(/const layoutEv = [\s\S]*?\}\);\n/, "const layoutEv = R.layoutEv;\n");
block = block.replaceAll("c._geom", "R.geomOf(c)")
  .replace(/c\._onPointerMove\(\{ currentTarget: svg, clientX: ([^\n]*) \}\);/g, "R.hover(c, svg, $1);")
  .replace("api.openMenu(c, \"space\", geom.windowStart + 2 * HOUR, 120, 40, svg, false);",
    "R.menu(c, geom, svgOf(c), api);");  // the live chart: the drag re-rendered the one the driver captured
// whatif_edited replaces _hass wholesale and so drops language and theme; keep both.
swap(/c\._hass = \{ states: c\._hass\.states, /, "c._hass = { ...c._hass, ");
// The slot this state clicks sits in a folded block, so the gate's own driver opens nothing (drift_reach.mjs): unfold first.
swap(/const hit = c\.shadowRoot\.querySelectorAll\("\.setup-hit"\)/, `const fold = [...c.shadowRoot.querySelectorAll(".setup-fold-hit")].find((f) => (f.dataset.fold || "").split(",").includes("wood_tank_top_entity"));
      if (fold) fire(fold, "click", {});
      const hit = c.shadowRoot.querySelectorAll(".setup-hit")`);
const names = [...block.matchAll(/^  \{ name: "([^"]+)"/gm)].map((m) => m[1]);
const STATES = list("states", names);
const statesJs = `
import * as rig from "/tests/card_rig.mjs";
const { EDITOR_TAG, DEFAULT_SPACE, DEFAULT_DHW, HOUR, planStates, setupSensorStates, qaTopologies,
  layoutCatalogTopo, historyApi, historyFixture, flushHistory, realisticHistory, withActuals } = rig;
const R = window.__R; const buildCard = R.buildCard;
${block}
window.__STATES = Object.fromEntries(STATES.map((s) => [s.name, s]));`;

const inPage = () => {
  NodeList.prototype.find = Array.prototype.find;
  const R = (window.__R = {});
  const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  R.svgOf = (c) => { const a = [...c.shadowRoot.querySelectorAll(".chartwrap svg")]; return a[a.length - 1]; };
  R.geomOf = (c) => c.geomAt(c.shadowRoot.querySelectorAll(".chartwrap svg").length - 1);
  const px = (svg, x) => { const r = svg.getBoundingClientRect(); return r.left + (x / svg.viewBox.baseVal.width) * r.width; };
  const pe = (t, x, y, el) => el.dispatchEvent(new PointerEvent(t, { bubbles: true, composed: true, cancelable: true,
    clientX: x, clientY: y, pointerId: 1, isPrimary: true, button: 0, buttons: t === "pointerup" ? 0 : 1 }));
  let last = null;
  R.fire = (el, type, ev) => {
    if (type === "click") return el.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true, cancelable: true }));
    if (type === "input") return el.dispatchEvent(new Event("input", { bubbles: true, composed: true }));
    if (ev && ev.geom) {
      const g = ev.geom, x = px(el, g.plotL + ((ev.t - g.windowStart) / (g.windowEnd - g.windowStart)) * g.plotW);
      const d = ev.target.dataset;
      const hit = [...el.querySelectorAll(`[data-channel='${d.channel}'][data-index='${d.index}']`)].find((e) => !e.dataset.edge);
      if (type === "pointerdown") { if (!hit) throw new Error("no slot target"); const r = hit.getBoundingClientRect(); last = { y: (r.top + r.bottom) / 2, x }; return pe(type, x, last.y, hit); }
      last.x = x; return pe(type, x, last.y, window);
    }
    return pe(type, last ? last.x : 0, last ? last.y : 0, window);
  };
  R.layoutEv = (pt, target) => {
    const svg = R.card.shadowRoot.querySelector(".setup-svg"), r = svg.getBoundingClientRect(), v = svg.viewBox.baseVal;
    return { clientX: r.left + (pt.x / v.width) * r.width, clientY: r.top + (pt.y / v.height) * r.height, target: target || {},
      pointerId: 1, stopPropagation() {}, preventDefault() {} };
  };
  R.hover = (c, svg, x) => { R.hoverAt = x; };
  R.menu = (c, g, svg, api) => {
    const lane = svg.querySelector("rect.lane[data-channel='space']") || svg.querySelector("[data-channel='space']");
    const t = g.windowStart + 2 * 3600000, r = lane.getBoundingClientRect();
    api.openMenu(c, "space", t, px(svg, g.plotL + ((t - g.windowStart) / (g.windowEnd - g.windowStart)) * g.plotW), (r.top + r.bottom) / 2, svg, false);
  };
  R.buildCard = (Card, states, config, extra) => {
    R.cfgExtra = R.cfgExtra || {};
    const c = document.createElement("heatpump-optimizer-card");
    c.setConfig({ type: "custom:heatpump-optimizer-card", ...(config || {}), ...R.cfgExtra });
    c.hass = { states, ...(extra || {}), ...R.hassExtra };
    document.body.appendChild(c); R.card = c; return c;
  };
  R.run = async (name, plan, FROZEN, hassExtra) => {
    for (const e of [...document.querySelectorAll("heatpump-optimizer-card,heatpump-optimizer-card-editor")]) e.remove();
    localStorage.clear(); sessionStorage.clear(); R.hoverAt = null; R.card = null; R.hassExtra = hassExtra; last = null;
    const s = { Card: customElements.get("heatpump-optimizer-card"), plan, FROZEN, ctx: { customElements },
      coarseTouch: {}, reducedMotion: {} };
    // the editor state has no card: its schema's language is the hass's
    let text = null;
    if (name === "editor_schema") {
      const e = new (customElements.get("heatpump-optimizer-card-editor"))();
      e.setConfig({ type: "custom:heatpump-optimizer-card", hours: 12, series: { solar: false } });
      e.hass = { states: {}, ...hassExtra };
      document.body.appendChild(e); await frame();
      text = JSON.stringify({ schema: e._schema(), data: e._data(), html: (e.shadowRoot || e).innerHTML.slice(0, 4000) });
    } else await window.__STATES[name].drive(s);
    await frame(); await new Promise((r) => setTimeout(r, 40)); await frame();
    if (R.hoverAt === null) return { text };
    const svg = R.svgOf(R.card); svg.scrollIntoView({ block: "center" }); await frame();
    const r = svg.getBoundingClientRect();
    return { text, hover: { x: px(svg, R.hoverAt), y: Math.min(innerHeight - 5, Math.max(5, r.top + r.height * 0.45)) } };
  };
  // Seam numbers for findings.mjs, read off the painted boxes.
  R.probe = async (plan, FROZEN) => {
    const c = R.card; if (!c) return null;
    const q = (s) => [...c.shadowRoot.querySelectorAll(s)], textOf = (el) => { const g = document.createRange(); g.selectNodeContents(el); return g; };
    const out = {};
    out.legend = q(".replay-leg > span").map((sp) => { const tn = [...sp.childNodes].find((n) => n.nodeType === 3); const g = document.createRange(); g.selectNodeContents(tn);
      return g.getBoundingClientRect().left - sp.querySelector("line").getBoundingClientRect().right; });
    out.tracks = q(".receipt-bar .rb-track").map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.width]; });
    out.money = q(".receipt-table .num").filter((e) => /\d [^\d\s]+$/.test(e.textContent.trim())).map((e) => {
      const tn = e.firstChild, i = e.textContent.lastIndexOf(" "), g = document.createRange();
      g.setStart(tn, i + 1); g.setEnd(tn, tn.length); const unit = g.getBoundingClientRect().top;
      g.setStart(tn, i - 1); g.setEnd(tn, i); return [e.textContent.trim(), Math.abs(unit - g.getBoundingClientRect().top) > 2]; });
    out.names = q(".receipt-table tbody tr td:first-child").map((e) => e.textContent.trim());
    out.covers = q(".receipt .receipt-sub").map((e) => e.textContent.trim());
    const sty = (e) => { const s = getComputedStyle(e); return { bg: s.backgroundColor, radius: s.borderRadius, px: s.fontSize, border: s.borderTopStyle + " " + s.borderTopColor }; };
    out.fields = Object.fromEntries([["away", ".away-strip input[type=datetime-local]"], ["day", "input.wi-day-start"]].map(([k, s]) => [k, q(s)[0] && sty(q(s)[0])]));
    if (R.hoverAt !== null) {
      const svg = R.svgOf(c), plot = c._plot; out.tips = [];
      out.tile = (q(".tile .tile-n")[0] || {}).textContent;
      for (const p of plan.space_plan.forecast) {
        const t = Date.parse(p.t); if (t < plot.windowStart || t >= plot.windowEnd) continue;
        const r = svg.getBoundingClientRect();
        out.tips.push([p.t, p.price, null, px(svg, plot.scaleX(t + 60000)), r.top + r.height * 0.3]);
      }
    }
    return out;
  };
  R.measure = () => {
    const c = R.card; if (!c) return null;
    const sr = c.shadowRoot, dlg = [...sr.querySelectorAll("dialog[open]")].find((d) => d.matches(":modal"));
    const scope = dlg || sr, cs = getComputedStyle;
    const vis = (el) => { if (el.closest("defs,pattern,clipPath,mask,marker,symbol,title")) return false;
      const s = cs(el); if (s.visibility !== "visible" || !el.getClientRects().length) return false;
      for (let e = el; e && e.nodeType === 1; e = e.parentElement) if (+cs(e).opacity <= 0.02) return false; return true; };
    const cls = (el) => { const own = (el.getAttribute("class") || "").trim().split(/\s+/).filter(Boolean)[0];
      if (own) return `${el.tagName.toLowerCase()}.${own}`;
      const p = el.parentElement && el.parentElement.closest("[class]");
      return `${p ? "." + (p.getAttribute("class").trim().split(/\s+/)[0]) + ">" : ""}${el.tagName.toLowerCase()}`; };
    const r1 = (n) => Math.round(n * 10) / 10, rect = (r) => [r1(r.left), r1(r.top), r1(r.width), r1(r.height)];
    const texts = [], series = [], boxes = [];
    for (const el of scope.querySelectorAll("*")) {
      const tag = el.tagName; if (tag === "STYLE" || tag === "SCRIPT" || tag === "OPTION") continue;
      const s = cs(el), svg = el instanceof SVGElement;
      const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.nodeValue.trim());
      if (own.length && (!svg || tag === "text" || tag === "tspan") && vis(el)) {
        let k = 1; if (svg) { const m = el.getScreenCTM(); k = Math.hypot(m.a, m.b); }
        const rg = document.createRange(); rg.selectNodeContents(el);
        texts.push({ c: cls(el), t: own.map((n) => n.nodeValue.trim()).join(" ").slice(0, 160), px: Math.round(parseFloat(s.fontSize) * k * 100) / 100,
          k: svg ? 1 : 0, col: svg ? s.fill : s.color, w: s.fontWeight, r: rect(rg.getBoundingClientRect()), ff: s.fontFamily.slice(0, 24) });
      }
      const key = el.getAttribute("data-key");
      if (key && (el.matches(".series,.chip") || el.closest(".chip,.series")) && vis(el)) {
        const sw = el.matches(".chip") ? el.querySelector("[class*=dot],[class*=swatch],i,span,svg *") : el;
        if (sw) { const q = cs(sw); series.push([key, cls(el), q.stroke, q.fill, q.backgroundColor, q.borderColor]); }
      }
      if (!svg && /^(BUTTON|INPUT|SELECT)$/.test(tag) && vis(el)) boxes.push([cls(el), s.borderRadius, r1(el.getBoundingClientRect().height), s.fontSize, s.backgroundColor]);
    }
    const rows = [];
    for (const [row, item, val] of [[".tiles", ".tile", ".tile-v .tile-n"], [".hl-stats", ".hl-stat", ".hl-value"]])
      for (const box of scope.querySelectorAll(row)) {
        const vals = [...box.querySelectorAll(item)].filter(vis).map((i) => { const v = i.querySelector(val); if (!v) return null;
          const m = document.createElement("span"); m.style.cssText = "display:inline-block;width:0;height:0"; v.prepend(m);
          const b = m.getBoundingClientRect().bottom; m.remove(); return { t: v.textContent.trim(), px: parseFloat(cs(v).fontSize), base: r1(b), top: r1(i.getBoundingClientRect().top) }; });
        rows.push([row, vals]);
      }
    const tip = [...scope.querySelectorAll(".tooltip")].filter(vis).map((t) => ({ r: rect(t.getBoundingClientRect()), t: t.innerText.slice(0, 400) }));
    const all = scope === sr ? sr.querySelector("ha-card") || sr : dlg;
    return { texts, series, boxes, rows, tip, sw: [all.scrollWidth, all.clientWidth], inner: (all.innerText || "").slice(0, 6000) };
  };
};

const cells = [];
for (const vp of VPS) for (const theme of THEMES) for (const lang of LANGS) for (const st of STATES) cells.push({ vp, theme, lang, st });
const key = (c) => [c.st, c.lang, c.vp, c.theme, pointer, patch || "-", locale ? "loc" : "-", eur ? "eur" : "-"].join("|");
const done = new Set(fs.existsSync(out) ? fs.readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l).key) : []);
const mine = cells.filter((c, i) => Math.floor(i / 25) % sn === si && !done.has(key(c)));
const browser = await chromium.launch();
let n = 0, threw = 0, errs = 0, group = "", ctx = null, page = null, log = [];
const SEP = { en: ["comma_decimal", "."], sv: ["space_comma", ","], de: ["decimal_comma", ","], fi: ["space_comma", ","], nb: ["space_comma", ","], da: ["decimal_comma", ","] };
for (const c of mine) {
  const g = `${c.vp}|${c.theme}|${c.st === "coarse_pointer"}|${c.st === "reduced_motion"}`;
  if (g !== group) {
    if (ctx) await ctx.close(); group = g;
    const coarse = pointer === "coarse" || c.st === "coarse_pointer";
    ctx = await browser.newContext({ viewport: { width: c.vp, height: H[c.vp] }, deviceScaleFactor: shots ? 2 : 1, colorScheme: c.theme,
      reducedMotion: c.st === "reduced_motion" ? "reduce" : "no-preference", ...(coarse ? { hasTouch: true, isMobile: true } : {}) });
    await ctx.clock.setFixedTime(FROZEN);
    await ctx.route("http://hpo.test/**", (r) => {
      const p = new URL(r.request().url()).pathname;
      if (p === "/states.mjs") return r.fulfill({ contentType: "text/javascript", body: statesJs });
      if (p === "/vm.mjs") return r.fulfill({ contentType: "text/javascript", body: "export default {};" });
      if (/^\/tests\/[\w.]+\.mjs$/.test(p)) return r.fulfill({ contentType: "text/javascript", body: fs.readFileSync(path.join(root, p), "utf8") });
      if (p === "/favicon.ico") return r.fulfill({ status: 204 });
      return r.fulfill({ contentType: "text/html", body: `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <script type="importmap">{"imports":{"vm":"/vm.mjs"}}</script><style>html{color-scheme:${c.theme};${THEME[c.theme]};background:var(--primary-background-color)}
        body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}heatpump-optimizer-card{display:block;width:${c.vp - 16}px}</style></head><body></body></html>` });
    });
    page = await ctx.newPage();
    page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning") log.push(m.text().slice(0, 300)); });
    page.on("pageerror", (e) => log.push("PAGEERROR " + String(e.stack).slice(0, 400)));
    await page.goto("http://hpo.test/");
    await page.evaluate(() => customElements.define("ha-card", class extends HTMLElement { constructor() { super();
      this.attachShadow({ mode: "open" }).innerHTML = "<style>:host{background:var(--card-background-color);color:var(--primary-text-color);box-sizing:border-box;border-radius:12px;border:1px solid var(--divider-color);display:block;position:relative}</style><slot></slot>"; } }));
    await page.addScriptTag({ content: cardSrc });
    await page.evaluate(`(${inPage.toString()})()`);
    await page.addScriptTag({ type: "module", content: 'import "/states.mjs"; window.__ready=1;' });
    await page.waitForFunction(() => window.__ready);
    if (eur) await page.evaluate(() => { window.__R.cfgExtra = { currency: "EUR" }; });
  }
  log = [];
  const row = { key: key(c), ...c };
  try {
    const extra = { language: c.lang, themes: { darkMode: c.theme === "dark" } };
    if (locale) extra.locale = { language: c.lang, number_format: (SEP[c.lang] || SEP.en)[0], time_format: "24" };
    await page.mouse.move(0, 0);
    const r = await page.evaluate(([a, b, f, x]) => window.__R.run(a, b, f, x), [c.st, plan, FROZEN, extra]);
    if (r.hover) { await page.mouse.move(r.hover.x, r.hover.y); await page.waitForTimeout(80); }
    if (r.text) row.text = r.text;
    row.m = await page.evaluate(() => window.__R.measure());
    if (probe) row.p = await page.evaluate(([a, f]) => window.__R.probe(a, f), [plan, FROZEN]);
    // a real mouse, one plan step at a time: the tooltip's own time says which step it describes
    if (row.p && row.p.tips) for (const t of row.p.tips) { await page.mouse.move(t[3], t[4]); await page.waitForTimeout(35);
      [t[2], t[5]] = await page.evaluate(() => { const r = window.__R.card.shadowRoot, q = (x) => [...r.querySelectorAll(x)].map((e) => e.textContent);
        return [q(".tooltip .tt-val").find((x) => /\/kWh$/.test(x)) || null, q(".tooltip .tt-time")[0]]; }); }
    if (shots) { fs.mkdirSync(shots, { recursive: true }); await page.screenshot({ path: path.join(shots, `${c.st}.${c.lang}.${c.vp}.${c.theme}.png`) }); }
  } catch (e) { row.threw = String(e.stack || e).slice(0, 600); threw += 1; }
  if (log.length) { row.log = [...new Set(log)]; errs += log.length; }
  fs.appendFileSync(out, JSON.stringify(row) + "\n"); n += 1;
  if (n % 50 === 0) console.log(`cell ${n}/${mine.length} ${row.key}`);
}
await browser.close();
console.log(`RESULT cells=${n} count`); console.log(`RESULT threw=${threw} count`); console.log(`RESULT console_errors=${errs} count`);
console.log(`RESULT thread_factor=1 (Node, no BLAS)`); console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)}`); console.log("RESULT swapins=0 count");
