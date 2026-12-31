// D4-s1 / D4.M1: every state of tests/card_drift.mjs x 6 languages x 3 viewports x 4 modes, in Chromium.
// Metric: per cell, the count and px of: text clipped or past its box, shared ink of two text runs, text
//   under WCAG AA contrast, interactive boxes under 24 px (44 px coarse), Tab steps that go back or show no
//   focus change, layout shift on hover, console errors.
// Run (repo root, after `PYTHONPATH=tests/hastub python3 tests/plan_view.py`):
//   NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <file.jsonl>
//     [--shard i/n] [--states a,b] [--langs en,de] [--vps 375,768,1280] [--modes light,dark,reduced,coarse]
//     [--text [--timefmt 12|24]]   (record the texts only, hass.locale set as HA sets it; read by copy.mjs)
//     [--translated]   (payload labels as topology.py:_TRANSLATIONS publishes them; the rig's are hand-written English)
//     [--card <card.js>]   (a perturbed copy of the card: the numbers must move)
// Then: node dev/audit/rounds/round13/D4/s1/summary.mjs <file.jsonl>...
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x64, Chromium headless shell 1260 (tests lane lock).
// Hooks: heatpump-optimizer-card.js:HeatpumpOptimizerCard, ExpandedDialog, SetupPage, WhatIfPanel.
// Counts are contention-immune: no wall or CPU number is reported.
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import path from "node:path";
import { execFileSync } from "node:child_process";
const { chromium } = createRequire(import.meta.url)("playwright");
const opt = (k, d) => { const i = process.argv.indexOf("--" + k); return i < 0 ? d : process.argv[i + 1]; };
const repo = process.cwd();
const cardSrc = readFileSync(opt("card", "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
const planPath = process.env.HPO_PLANDATA ||
  `/tmp/plandata-${createHash("sha256").update(path.join(repo, "tests")).digest("hex").slice(0, 12)}.json`;
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600000;
const between = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw new Error("anchor " + a); return s.slice(i, j); };
const lane = readFileSync("tests/card_browser.mjs", "utf8");
const drift = readFileSync("tests/card_drift.mjs", "utf8");
const rig = readFileSync("tests/card_rig.mjs", "utf8");
const THEMES = new Function(between(lane, "const THEMES = {", "const VIEWPORTS") + "return THEMES;")();
// The lane's own instrument, with its closures exported.
const instrument = between(lane, "function instrument() {", "// ---- the host side").replace(/\n}\n[\s\S]*$/, "\n}").replace("H.measure = ",
  "Object.assign(H,{targets,textRuns,visible,desc,root,scope,allEls});\n  H.measure = ");
// The rig's payload builders and the drift gate's drivers, run in the page against the real DOM.
const rigBody = rig.replace(/^import .*$/gm, "").replace(/^export /gm, "");
const states = between(drift, "// --- the states ---", 'if (args.includes("--list"))')
  .replaceAll("clientX: plot.scaleX(", "clientX: __left(svg) + __k(svg) * plot.scaleX(")
  .replaceAll("card.shadowRoot.querySelector", "__view(card).querySelector")
  .replaceAll("c.shadowRoot.querySelector", "__view(c).querySelector");
// What each driven state must show; a driver that missed would measure a state it never reached.
const REACH = { shared_steps_hover: ".tooltip", tooltip_hover: ".tooltip", draft_dirty_menu_open: ".slot-menu", picker_open_filtered: ".setup-picker",
  coarse_pointer: "dialog[open] .chartwrap svg", layout_editing_dragged: ".layout-save", layout_editing_tidy: ".layout-tidy", score_open: ".sb-row" };
const driver = `(() => {
NodeList.prototype.find = Array.prototype.find; NodeList.prototype.findIndex = Array.prototype.findIndex;
NodeList.prototype.filter = Array.prototype.filter; NodeList.prototype.map = Array.prototype.map;
const __view = (c) => c.shadowRoot.querySelector('dialog[open]') || c.shadowRoot;
const __k = (svg) => svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
const __left = (svg) => svg.getBoundingClientRect().left;
const mm = window.matchMedia.bind(window); const force = { coarse: false, reduced: false };
window.matchMedia = (q) => { const r = mm(q);
  const f = (/pointer: *coarse/.test(q) && force.coarse) || (/prefers-reduced-motion/.test(q) && force.reduced);
  return f ? { matches: true, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} } : r; };
${rigBody.replace(/^function buildCard/m, "function buildCardStub")}
const __tr = (v) => { if (v && typeof v === "object") for (const k of Object.keys(v)) { if (typeof v[k] === "string" && window.__cell.tr[v[k]] && k !== "key" && k !== "place") { v[k] = window.__cell.tr[v[k]]; window.__cell.nTr = (window.__cell.nTr || 0) + 1; } else __tr(v[k]); } };
function buildCard(Card, st, config, extra) {
  if (window.__cell.tr) for (const e of Object.values(st)) for (const k of ["setup_topology", "sensor_advisor"]) if (e.attributes && e.attributes[k]) { e.attributes[k] = JSON.parse(JSON.stringify(e.attributes[k])); __tr(e.attributes[k]); }
  const c = document.createElement(CARD_TAG);
  c.setConfig({ type: "custom:" + CARD_TAG, ...(config || {}) });
  const hass = { states: st, ...(extra || {}), language: window.__cell.lang, themes: { darkMode: window.__cell.dark }, ...(window.__cell.locale ? { locale: window.__cell.locale,
    // what HA's frontend hands a card: its own locale-aware state formatter
    formatEntityState: (x) => { const u = (x.attributes || {}).unit_of_measurement, d = (String(x.state).split(".")[1] || "").length;
      return isFinite(x.state) && x.state !== "" ? new Intl.NumberFormat(window.__cell.lang, { minimumFractionDigits: d, maximumFractionDigits: d }).format(Number(x.state)) + (u ? " " + u : "") : x.state; } } : {}) };
  c.hass = hass; document.body.appendChild(c); c.hass = hass; window.__card = c; return c;
}
${states}
fire = (el, type, ev) => {
  let x = 0, y = 0, at = el;
  if (ev && ev.__x !== undefined) { const r = el.getBoundingClientRect(); x = r.left + ev.__x * __k(el); y = r.top + r.height / 2; }
  const ds = ev && ev.target && !(ev.target instanceof Element) && ev.target.dataset;
  if (ds && ds.channel) at = el.querySelector('[data-channel="' + ds.channel + '"][data-index="' + ds.index + '"]') || el;
  if (type.startsWith("pointer")) at.dispatchEvent(new PointerEvent(type, { bubbles: true, composed: true, cancelable: true,
    clientX: x, clientY: y, pointerId: 1, isPrimary: true, button: 0, buttons: type === "pointerup" ? 0 : 1 }));
  else if (type === "click") at.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true, cancelable: true }));
  else at.dispatchEvent(new Event(type, { bubbles: true, composed: true }));
};
evAt = (geom, t, target) => ({ __x: xOf(geom, t), target });
layoutEv = (pt, target) => {
  const svg = window.__card.shadowRoot.querySelector("dialog .setup-svg"), r = svg.getBoundingClientRect();
  return { clientX: r.left + (pt.x / svg.viewBox.baseVal.width) * r.width, clientY: r.top + (pt.y / svg.viewBox.baseVal.height) * r.height,
    target: target || {}, currentTarget: svg, pointerId: 1, button: 0, ...noop };
};
window.__names = STATES.map((s) => s.name);
window.__drive = async (name, plan, frozen) => {
  const s = { Card: customElements.get(CARD_TAG), plan, FROZEN: frozen, ctx: { customElements },
    coarseTouch: { set on(v) { force.coarse = v; } }, reducedMotion: { set on(v) { force.reduced = v; } } };
  const r = await STATES.find((x) => x.name === name).drive(s);
  await new Promise((ok) => setTimeout(ok, 40));
  // The simulated cost's late render closes the stub-timed menu: open it again on the settled card.
  if (name === "draft_dirty_menu_open") { const svg = svgOf(r), g = r._geom; r.lanes.openMenu("space", g.windowStart + 2 * HOUR, 120, 40, svg, false); }
  // The gate's driver looks for a slot the unset fold hides: unfold it, then press it as a reader would.
  if (name === "picker_open_filtered") { const q = (x) => [...__view(r).querySelectorAll(x)];
    const f = q(".setup-fold-hit").find((e) => (e.dataset.fold || "").split(",").includes("wood_tank_top_entity")); if (f) fire(f, "click", {});
    const h = q(".setup-hit").find((e) => e.dataset.key === "wood_tank_top_entity"); if (h) fire(h, "click", {});
    const b = q(".sp-filter")[0]; if (b) { b.value = "example"; fire(b, "input", {}); } await new Promise((ok) => setTimeout(ok, 40)); }
  return r && typeof r.text === "string" ? r.text : null;
};
})();`.replace("const fire = ", "let fire = ").replace("const evAt = ", "let evAt = ").replace("const layoutEv = ", "let layoutEv = ");

// What the lane does not measure: run in the page.
const extra = `(() => { const H = window.__p9;
const lab = (el) => H.desc(el) + (el.dataset && (el.dataset.key || el.dataset.page) ? "[" + (el.dataset.key || el.dataset.page) + "]" : "");
H.lab = lab;
H.raw = (floor) => H.targets().filter((t) => Math.min(t.r.width, t.r.height) < floor - 0.05).map((t) => {
  const l = t.el.closest("label"), r = l ? l.getBoundingClientRect() : t.r;
  return Math.min(r.width, r.height) >= floor - 0.05 ? null : lab(t.el) + " " + r.width.toFixed(1) + "x" + r.height.toFixed(1); }).filter(Boolean);
H.past = () => { const out = [];
  for (const run of H.textRuns()) { const q = run.rect;
    if (run.isSvg) { const s = run.el.ownerSVGElement.getBoundingClientRect();
      const o = Math.max(s.left - q.left, q.right - s.right, s.top - q.top, q.bottom - s.bottom);
      if (o > 0.5) out.push("svg " + lab(run.el) + ' "' + run.txt.slice(0, 40) + '" ' + o.toFixed(1));
      const g = run.el.closest("g.setup-box, g.pv-part, g.pv-valve"), b = g && g.querySelector("rect");
      if (b) { const br = b.getBoundingClientRect(); const cx = (q.left + q.right) / 2, cy = (q.top + q.bottom) / 2;
        if (cx > br.left && cx < br.right && cy > br.top && cy < br.bottom) { const p = Math.max(br.left - q.left, q.right - br.right);
          if (p > 0.5) out.push("svgbox " + lab(run.el) + ' "' + run.txt.slice(0, 40) + '" ' + p.toFixed(1)); } }
    } else { let n = run.el; while (n && getComputedStyle(n).display.startsWith("inline") && n.tagName !== "BUTTON" && !getComputedStyle(n).display.includes("block")) n = n.parentElement;
      if (n) { const b = n.getBoundingClientRect(), o = Math.max(b.left - q.left, q.right - b.right);
        if (o > 0.5) out.push("box " + lab(run.el) + ' "' + run.txt.slice(0, 40) + '" ' + o.toFixed(1)); } } }
  return out; };
H.page = () => { const d = document.documentElement, s = H.scope(), o = [];
  if (d.scrollWidth > innerWidth + 1) o.push("page " + (d.scrollWidth - innerWidth));
  if (s.scrollWidth > s.clientWidth + 1) o.push("dialog " + (s.scrollWidth - s.clientWidth)); return o; };
const deep = () => { let a = document.activeElement; while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement; return a; };
const look = (el) => { const out = []; for (const n of [el, el.parentElement, el.nextElementSibling, el.previousElementSibling, ...el.querySelectorAll("*")].slice(0, 40)) {
  if (!n) continue; const c = getComputedStyle(n);
  out.push([c.outlineStyle === "none" ? 0 : c.outlineWidth + c.outlineColor, c.boxShadow, c.borderColor, c.backgroundColor, c.stroke, c.strokeWidth, c.fill].join("|")); } return out.join(";"); };
H.stops = [];
H.step = () => { const a = deep(); if (!a || a === document.body) return 0; if (H.stops.length && H.stops.at(-1).el !== a && H.stops.some((s) => s.el === a)) return -1;
  if (!H.stops.length || H.stops.at(-1).el !== a) H.stops.push({ el: a, on: look(a) }); return 1; };
H.walkEnd = () => { const a = deep(); if (a) a.blur(); window.scrollTo(0, 0);
  for (const e of H.allEls()) if (e.scrollTop || e.scrollLeft) { e.scrollTop = 0; e.scrollLeft = 0; }
  const reached = new Set(H.stops.map((s) => s.el)), radio = (e) => e.getAttribute("tabindex") === "-1";
  const missed = H.targets().filter((t) => t.el.matches("button,select,input,textarea,a[href],[role=button],[tabindex]") && !reached.has(t.el) && !radio(t.el)).map((t) => lab(t.el));
  const pointerOnly = H.targets().filter((t) => !t.el.matches("button,select,input,textarea,a[href],summary,label,option,[role],[tabindex]") && !t.el.closest("label,button,select,[role=button],[tabindex]")).map((t) => lab(t.el));
  const st = H.stops.map((s) => { const r = s.el.getBoundingClientRect(); return { el: s.el, n: lab(s.el), x: r.left, y: r.top, w: r.width, h: r.height, ring: look(s.el) !== s.on }; }).filter((s) => s.w && s.h);
  const domFirst = H.allEls().find((e) => reached.has(e)); const back = []; for (let i = 1; i < st.length; i++) { const p = st[i - 1], q = st[i]; if (q.el === domFirst) continue; // the modal's wrap
    if (p.y - q.y > 0.6 * Math.max(p.h, q.h, 16) && q.x <= p.x + p.w) back.push(p.n + "->" + q.n); }
  return { n: st.length, back, noring: st.filter((s) => !s.ring).map((s) => s.n), missed, pointerOnly }; };
// The width a pointer really has across each editor pipe: hit-tested along the normal at its middle, not read from an attribute.
H.pipes = () => H.scope().querySelectorAll ? [...H.scope().querySelectorAll(".layout-pipe-hit")].map((e) => { e.scrollIntoView({ block: "center", inline: "center" });
  let best = 0; const L = e.getTotalLength(), m = e.getScreenCTM(); for (const f of [0.3, 0.4, 0.5, 0.6, 0.7]) { const a = e.getPointAtLength(L * f).matrixTransform(m), b = e.getPointAtLength(L * f + 1).matrixTransform(m);
    const d = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = -(b.y - a.y) / d, ny = (b.x - a.x) / d; const edge = e.dataset.hitEdge; let n = 0;
    const mine = (t) => { const x = a.x + nx * t, y = a.y + ny * t, q = H.root().elementFromPoint(x, y); return q && (q === e || (q.dataset && (q.dataset.edge === edge || q.dataset.hitEdge === edge))); };
    if (!mine(0)) continue; for (let t = 0; t < 60 && mine(t); t += 0.25) n += 0.25; for (let t = -0.25; t > -60 && mine(t); t -= 0.25) n += 0.25; best = Math.max(best, n); }
  return +best.toFixed(2); }) : [];
H.hoverables = () => { H.hv = H.targets().map((t) => t.el); return H.hv.length; };
H.hoverAt = (i) => { const e = H.hv[i]; e.scrollIntoView({ block: "nearest", inline: "nearest" }); const r = e.getBoundingClientRect();
  H.snap = H.textRuns().filter((q) => !q.el.closest(".tooltip,.slot-menu")).map((q) => [q.el, q.el.getBoundingClientRect(), q.txt]);
  return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; };
H.hoverDiff = (i) => { let w = 0, who = ""; for (const [e, r, t] of H.snap) { if (!e.isConnected) continue; const q = e.getBoundingClientRect();
  const d = Math.max(Math.abs(q.left - r.left), Math.abs(q.top - r.top)); if (d > w) { w = d; who = lab(e) + " " + t.slice(0, 20); } }
  return w > 0.5 ? lab(H.hv[i]) + " moves " + who + " " + w.toFixed(1) : null; };
})();`;

const TR = process.argv.includes("--translated") ? JSON.parse(execFileSync(process.env.HPO_PY || "python3", ["-c",
  "import sys,json;sys.path[:0]=['tests/hastub','custom_components'];from heatpump_optimizer import topology as t;print(json.dumps(t._TRANSLATIONS))"], { encoding: "utf8", maxBuffer: 1 << 26 })) : null;
const VP = { 375: [375, 812], 768: [768, 1024], 1280: [1280, 800] };
const names = [...between(drift, "const STATES = [", "\n];").matchAll(/^  \{ name: "(\w+)"/gm)].map((m) => m[1]);
const pick = (k, all) => (opt(k) ? opt(k).split(",") : all);
const [si, sn] = opt("shard", "0/1").split("/").map(Number);
const out = opt("out"); if (!out) throw new Error("--out");
const done = new Set(existsSync(out) ? readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l).cell) : []);
const TEXT = process.argv.includes("--text");
const PAGE = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style id="theme"></style></head><body></body></html>`;
const browser = await chromium.launch();
let k = 0;
for (const mode of pick("modes", ["light", "dark", "reduced", "coarse"])) for (const vp of pick("vps", ["375", "768", "1280"])) {
  const theme = mode === "dark" ? "dark" : "light", [w, h] = VP[vp];
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, colorScheme: theme,
    reducedMotion: mode === "reduced" ? "reduce" : "no-preference", ...(mode === "coarse" ? { hasTouch: true, isMobile: true } : {}) });
  await ctx.clock.setFixedTime(FROZEN);
  await ctx.route("http://hpo.test/**", (r) => r.fulfill({ contentType: "text/html", body: PAGE }));
  let page = null, errs = [];
  for (const lang of pick("langs", ["da", "de", "en", "fi", "nb", "sv"])) for (const name of pick("states", names)) {
    const cell = `${name}\t${lang}\t${vp}\t${mode}`;
    if (k++ % sn !== si || done.has(cell)) continue;
    const rec = { cell };
    try {
      if (!page) { page = await ctx.newPage(); page.on("console", (m) => { if (m.type() === "error") errs.push(m.text().slice(0, 200)); });
        page.on("pageerror", (e) => errs.push("uncaught " + String(e.message).slice(0, 200))); }
      await page.goto("http://hpo.test/"); errs = [];
      await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
      await page.evaluate(([css, w2, c]) => { window.__cell = c;
        document.getElementById("theme").textContent = `html{${css};background:var(--primary-background-color)}body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}heatpump-optimizer-card{display:block;width:${w2}px}`;
        if (!customElements.get("ha-card")) customElements.define("ha-card", class extends HTMLElement { constructor() { super();
          this.attachShadow({ mode: "open" }).innerHTML = "<style>:host{background:var(--card-background-color,white);color:var(--primary-text-color);box-sizing:border-box;border-radius:12px;border:1px solid var(--divider-color,#e0e0e0);display:block;position:relative;}</style><slot></slot>"; } });
      }, [THEMES[theme], w - 16, { lang, dark: theme === "dark", tr: TR ? TR[lang] || {} : null, locale: TEXT ? { language: lang, number_format: "language", time_format: opt("timefmt", "language") } : null }]);
      await page.addScriptTag({ content: cardSrc });
      await page.addScriptTag({ content: `(${instrument.trim()})();` });
      await page.addScriptTag({ content: driver });
      await page.addScriptTag({ content: extra });
      const text = await page.evaluate(([n, p, f]) => window.__drive(n, p, f), [name, plan, FROZEN]);
      if (text !== null) {
        rec.editor = await page.evaluate(() => { const e = document.createElement("heatpump-optimizer-card-editor"); e.setConfig({ hours: 12 });
          e.hass = { states: {}, language: window.__cell.lang }; const f = e._form;
          return f.schema.flatMap((s) => s.schema ? [s, ...s.schema] : [s]).map((s) => [s.name, f.computeLabel(s), f.computeHelper(s) || null]); });
      } else if (TEXT) {
        rec.text = await page.evaluate(() => window.__p9.textRuns().map((q) => q.txt));
      } else {
        await page.evaluate(async () => { for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { /* infinite */ } }
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); });
        const m = await page.evaluate((c) => { const H = window.__p9; const r = H.measure(c); r.raw = H.raw(c ? 44 : 24); r.past = H.past(); r.page = H.page(); r.cut = H.textRuns().filter((q) => /\u2026$/.test(q.txt)).map((q) => H.lab(q.el) + ' "' + q.txt + '"'); r.targets = H.targets().length; return r; }, mode === "coarse");
        Object.assign(rec, { runs: m.runs, targets: m.targets, unknown: m.unknownColour, contrast: m.contrast, overflow: m.overflow, small: m.small, raw: m.raw, popups: m.popups, options: m.options, past: m.past, page: m.page, cut: m.cut, ink: [], uninked: [] });
        if (REACH[name] && !(await page.evaluate((q) => { const H = window.__p9; return [...H.root().querySelectorAll(q)].some((e) => H.visible(e)); }, REACH[name]))) rec.unreached = [`${name} shows no ${REACH[name]}`];
        for (const p of m.boxPairs) {
          const { clip, why } = await page.evaluate((q) => window.__p9.reveal(q), p);
          if (!clip) { rec.uninked.push(`${p.at} x ${p.bt}: ${why}`); continue; }
          const shots = [];
          for (const i of [p.a, p.b]) { await page.evaluate((q) => window.__p9.inkMode(q), i);
            shots.push("data:image/png;base64," + (await page.screenshot({ clip })).toString("base64")); }
          await page.evaluate(() => window.__p9.inkMode(null));
          const shared = await page.evaluate(([a, b]) => window.__p9.inkShared(a, b), shots);
          if (shared > 0) rec.ink.push(`${p.at} x ${p.bt} ${shared}`);
        }
        if (opt("shots")) await page.screenshot({ path: path.join(opt("shots"), cell.replaceAll("\t", "_") + ".png") });
        if (name.startsWith("layout_editing")) rec.pipes = await page.evaluate(() => window.__p9.pipes());
        if (mode === "light") {
          rec.shift = [];
          const n = await page.evaluate(() => window.__p9.hoverables());
          for (let i = 0; i < n; i++) { await page.mouse.move(0, 0); const at = await page.evaluate((j) => window.__p9.hoverAt(j), i);
            await page.mouse.move(at.x, at.y); const d = await page.evaluate((j) => window.__p9.hoverDiff(j), i); if (d) rec.shift.push(d); }
          rec.hovered = n; await page.mouse.move(0, 0);
          await page.evaluate(() => { if (document.activeElement) document.activeElement.blur(); window.scrollTo(0, 0); });
          for (let i = 0, off = 0; i < 250 && off < 3; i++) { await page.keyboard.press("Tab"); const s = await page.evaluate(() => window.__p9.step()); if (s < 0) break; if (!s) off++; }
          rec.tab = await page.evaluate(() => window.__p9.walkEnd());
        }
      }
      if (TR) rec.translated = await page.evaluate(() => window.__cell.nTr || 0);
      rec.console = errs.slice();
    } catch (e) { rec.threw = String((e && e.message) || e).slice(0, 300); if (page) await page.close().catch(() => {}); page = null; }
    appendFileSync(out, JSON.stringify(rec) + "\n");
    console.log(`${new Date().toISOString().slice(11, 19)} ${cell.replaceAll("\t", " ")}${rec.threw ? " THREW " + rec.threw : ""}`);
  }
  await ctx.close();
}
await browser.close();
