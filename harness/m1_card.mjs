// D4 step M1 harness (R12 pre-intake, slice 1): the card in real Chromium.
//
//   HPO_PLANDATA=<plan.json from tests/plan_view.py> \
//   node harness/m1_card.mjs --repo <export root> --out <dir> \
//        [--states a,b] [--langs en,sv] [--views 375x812] [--themes light] [--modes default] [--jobs 6]
//
// Universe: every state `node tests/card_drift.mjs --list` prints x every
// language on check_scopes --population's `language` row x viewports
// 375x812,768x1024,1280x800 x themes light,dark x modes default,reduced,coarse.
// Each state's driver is card_drift.mjs's own, run in the page (the drift
// file's STATES block and the rig's pure helpers are served as one module);
// `fire()` works because addEventListener is wrapped to record `_listeners`.
// The language is forced to the cell's language through hass.language.
//
// Instrumented symbol: the shipped card `custom_components/heatpump_optimizer/
// www/heatpump-optimizer-card.js` (HeatpumpOptimizerCard, its dialog pages).
// Count keys: P1 = pairs of visible text line boxes (Range rects, clipped to
// overflow ancestors, topmost by elementFromPoint) intersecting >0.5px in
// both axes; P1o = text line boxes past their element's border box or their
// clipping ancestor by >0.5px; P2 = text runs below 4.5:1 (3:1 large) from
// computed colours composited over the first opaque ancestor background;
// F1 = interactive elements under 24px (44 coarse) in either dimension;
// F2 = tab stops out of visual order / without a focus indicator / focusables
// never reached; P4 = console errors and page errors; HS = hover shifts.
// RESULT lines: one per metric, summed over cells; per-cell rows in cells.jsonl.
import fs from "fs";
import path from "path";
import { createRequire } from "module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf("--" + k); return i >= 0 ? argv[i + 1] : d; };
const repo = path.resolve(opt("repo", "."));
const out = path.resolve(opt("out", "m1-out"));
fs.mkdirSync(out, { recursive: true });
const planPath = process.env.HPO_PLANDATA;
if (!planPath || !fs.existsSync(planPath)) { console.error("set HPO_PLANDATA"); process.exit(2); }
const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
const HOUR = 3600000;
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;

// --- the served module ----------------------------------------------------
const rigSrc = fs.readFileSync(path.join(repo, "tests/card_rig.mjs"), "utf8")
  .replace(/^import vm from "vm";$/m, "const vm = null;")
  .replace(/^import \{ makeDomStub \} from "\.\/dom_stub\.mjs";$/m, "const makeDomStub = null;")
  .replace(/export function buildCard\(Card, states, config, hassExtra\) \{/,
    "export function buildCard(Card, states, config, hassExtra) { return window.__hpoBuild(Card, states, config, hassExtra);");
const drift = fs.readFileSync(path.join(repo, "tests/card_drift.mjs"), "utf8");
const a = drift.indexOf("// --- the states");
const b = drift.indexOf('if (args.includes("--list"))');
if (a < 0 || b < 0) { console.error("card_drift.mjs markers moved"); process.exit(2); }
const statesSrc = rigSrc + "\n" + drift.slice(a, b) + "\nexport { STATES, api };\n";
// --card swaps in a perturbed copy of the card (the judge's perturbation arm)
const cardSrc = fs.readFileSync(opt("card") ? path.resolve(opt("card")) : path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");

const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;--text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;--card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;--card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};
const INDEX = `<!doctype html><html><head><meta charset="utf-8"><style id="theme"></style>
<style>body{margin:0;padding:16px;background:var(--primary-background-color);font-family:Roboto,Noto,sans-serif}
#host{max-width:900px}heatpump-optimizer-card{display:block}</style></head><body><div id="host"></div>
<script>
for (const k of ['find','filter','map','some','every','findIndex','includes','indexOf','slice','reduce']) if (!NodeList.prototype[k]) NodeList.prototype[k]=Array.prototype[k];
for (const k of ['find','filter','map','some','every','findIndex','includes','indexOf','slice','reduce']) if (!HTMLCollection.prototype[k]) HTMLCollection.prototype[k]=Array.prototype[k];
(function(){const o=EventTarget.prototype.addEventListener,r=EventTarget.prototype.removeEventListener;
EventTarget.prototype.addEventListener=function(t,f,x){try{(this._listeners=this._listeners||{});(this._listeners[t]=this._listeners[t]||[]).push(f);}catch(e){}return o.call(this,t,f,x)};
EventTarget.prototype.removeEventListener=function(t,f,x){try{const a=(this._listeners||{})[t]||[];const i=a.indexOf(f);if(i>=0)a.splice(i,1);}catch(e){}return r.call(this,t,f,x)};})();
</script><script src="/card.js"></script></body></html>`;

// --- in-page measurement ----------------------------------------------------
function measureInPage({ coarse }) {
  const card = document.querySelector("#host heatpump-optimizer-card");
  const res = { p1: [], p1o: [], p2: [], f1: [], textRuns: 0, interactive: 0 };
  if (!card || !card.shadowRoot) { res.nocard = true; return res; }
  const root = card.shadowRoot;
  const dlg = root.querySelector("dialog[open]");
  const scope = dlg || root;
  const rgba = (s) => (String(s).match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((acc, v, i) => acc + v * [0.2126, 0.7152, 0.0722][i], 0);
  const ratio = (fg, bg) => { const [l1, l2] = [lum(fg), lum(bg)].sort((x, y) => y - x); return (l1 + 0.05) / (l2 + 0.05); };
  const up = (e) => e.parentElement || (e.parentNode && e.parentNode.host) || null;
  const bgOf = (el) => {
    for (let e = el; e; e = up(e)) {
      const c = rgba(getComputedStyle(e).backgroundColor);
      if (c.length === 3 || (c.length === 4 && c[3] === 1)) return c;
    }
    return rgba(getComputedStyle(document.body).backgroundColor);
  };
  const opacityOf = (el) => { let o = 1; for (let e = el; e; e = up(e)) o *= parseFloat(getComputedStyle(e).opacity); return o; };
  const visible = (el) => { const cs = getComputedStyle(el); return cs.visibility === "visible" && cs.display !== "none" && opacityOf(el) > 0.05; };
  const clipOf = (el) => {
    let r = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
    let stopX = false, stopY = false;
    for (let e = up(el); e; e = up(e)) {
      if (!(e instanceof Element)) continue;
      const cs = getComputedStyle(e);
      if (cs.overflowX !== "visible" || cs.overflowY !== "visible") {
        const b = e.getBoundingClientRect();
        // a scroller excuses its own scrolling axis from here outwards:
        // text past its edge in that axis is reachable by scrolling
        const sx = /(auto|scroll)/.test(cs.overflowX) && e.scrollWidth > e.clientWidth + 1;
        const sy = /(auto|scroll)/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 1;
        if (sx) stopX = true;
        if (sy) stopY = true;
        if (!stopX) { r.l = Math.max(r.l, b.left); r.r = Math.min(r.r, b.right); }
        if (!stopY) { r.t = Math.max(r.t, b.top); r.b = Math.min(r.b, b.bottom); }
        if (stopX && stopY) break;
      }
    }
    return r;
  };
  const name = (el) => {
    const cls = el.getAttribute && el.getAttribute("class");
    return `${el.tagName.toLowerCase()}${cls ? "." + String(cls).trim().split(/\s+/).join(".") : ""}${el.dataset && el.dataset.page ? "[page=" + el.dataset.page + "]" : ""}${el.dataset && el.dataset.key ? "[key=" + el.dataset.key + "]" : ""}`;
  };
  // text line boxes
  const boxes = [];
  const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
  const skipDialog = !dlg;
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.textContent.trim();
    if (!t) continue;
    const el = n.parentElement;
    if (!el || ["STYLE", "SCRIPT", "TITLE", "OPTION"].includes(el.tagName)) continue;
    if (skipDialog && el.closest("dialog")) continue;
    if (el.closest("title, desc, defs, clipPath, mask, pattern")) continue;
    if (!visible(el)) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const clip = clipOf(el);
    const own = el.getBoundingClientRect();
    const rects = [...range.getClientRects()].filter((r) => r.width > 0.5 && r.height > 0.5);
    if (!rects.length) continue;
    res.textRuns++;
    for (const r of rects) {
      // past its own box / past its clip
      const isSvg = el instanceof SVGElement;
      if (!isSvg) {
        const past = Math.max(own.left - r.left, r.right - own.right, own.top - r.top - 2, r.bottom - own.bottom - 2);
        const cs = getComputedStyle(el);
        const clipsSelf = cs.overflowX !== "visible";
        if (past > 0.5 && !clipsSelf) res.p1o.push({ kind: "own", el: name(el), px: +past.toFixed(1), text: t.slice(0, 40) });
      }
      const cut = Math.max(clip.l - r.left, r.right - clip.r, clip.t - r.top, r.bottom - clip.b);
      const inside = r.right > clip.l && r.left < clip.r && r.bottom > clip.t && r.top < clip.b;
      if (inside && cut > 0.5) res.p1o.push({ kind: "clip", el: name(el), px: +cut.toFixed(1), text: t.slice(0, 40) });
      if (!inside) continue;
      boxes.push({ el, n, t, l: Math.max(r.left, clip.l), r: Math.min(r.right, clip.r), tp: Math.max(r.top, clip.t), b: Math.min(r.bottom, clip.b) });
    }
    // contrast
    let fgEl = el, fg, bg, isLarge;
    const cs = getComputedStyle(el);
    if (el.closest("[disabled], [aria-disabled=true]")) continue;
    const fs_ = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
    isLarge = fs_ >= 24 || (bold && fs_ >= 18.66);
    if (el instanceof SVGElement) {
      const c = rgba(cs.fill);
      if (c.length < 3 || cs.fill === "none") continue;
      // background: the topmost non-text svg shape under the run's centre, else the html bg
      const r0 = rects[0];
      const cx = (r0.left + r0.right) / 2, cy = (r0.top + r0.bottom) / 2;
      bg = bgOf(el.ownerSVGElement || el);
      const under = root.elementsFromPoint(cx, cy).filter((e) => e instanceof SVGGeometryElement && !(e instanceof SVGTextContentElement) && e !== el);
      for (const u of under) { const f = rgba(getComputedStyle(u).fill); const fo = parseFloat(getComputedStyle(u).fillOpacity) * opacityOf(u); if (f.length >= 3 && (f.length === 3 || f[3] === 1) && getComputedStyle(u).fill !== "none" && fo >= 0.99) { bg = f.slice(0, 3); break; } }
      const a2 = (c.length === 4 ? c[3] : 1) * parseFloat(cs.fillOpacity) * opacityOf(el);
      fg = c.slice(0, 3).map((v, i) => v * a2 + bg[i] * (1 - a2));
    } else {
      bg = bgOf(el);
      const c = rgba(cs.color);
      const a2 = (c.length === 4 ? c[3] : 1) * opacityOf(el);
      fg = c.slice(0, 3).map((v, i) => v * a2 + bg[i] * (1 - a2));
    }
    const rr = ratio(fg, bg);
    const need = isLarge ? 3 : 4.5;
    if (rr + 1e-9 < need) res.p2.push({ el: name(fgEl), ratio: +rr.toFixed(2), need, text: t.slice(0, 40), fg: fg.map(Math.round).join(","), bg: bg.map(Math.round).join(",") });
  }
  // overlap
  const topAt = (x, y) => { const e = root.elementFromPoint(x, y); return e; };
  const seenPair = new Set();
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const A = boxes[i], B = boxes[j];
    if (A.n === B.n) continue;
    const w = Math.min(A.r, B.r) - Math.max(A.l, B.l), h = Math.min(A.b, B.b) - Math.max(A.tp, B.tp);
    if (w <= 0.5 || h <= 0.5) continue;
    const cx = (Math.min(A.r, B.r) + Math.max(A.l, B.l)) / 2, cy = (Math.min(A.b, B.b) + Math.max(A.tp, B.tp)) / 2;
    const top = topAt(cx, cy);
    const hits = (X) => top && (top === X.el || X.el.contains(top) || top.contains(X.el));
    // one of them painted over by an opaque other: occluded, not a collision
    if (top && !hits(A) && !hits(B)) continue;
    if (top && (hits(A) !== hits(B))) {
      // the visible one may sit on an opaque box that hides the other
      const vis = hits(A) ? A : B;
      let e = top, opaque = false;
      for (; e && e !== vis.el.parentElement; e = up(e)) { const c = rgba(getComputedStyle(e).backgroundColor); if (c.length === 3 || c[3] === 1) { opaque = true; break; } }
      if (opaque) continue;
    }
    const key = name(A.el) + " | " + name(B.el);
    if (seenPair.has(key + A.t + B.t)) continue; seenPair.add(key + A.t + B.t);
    res.p1.push({ a: name(A.el), at: A.t.slice(0, 30), b: name(B.el), bt: B.t.slice(0, 30), w: +w.toFixed(1), h: +h.toFixed(1) });
  }
  // hit targets
  const min = coarse ? 44 : 24;
  const SEL = "button, a[href], input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab], [role=checkbox], [role=switch], [role=menuitem], [role=option], [role=slider], [role=radio], [tabindex]:not([tabindex='-1'])";
  for (const el of scope.querySelectorAll(SEL)) {
    if (skipDialog && el.closest("dialog")) continue;
    if (!visible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 0.5 || r.height < 0.5) continue;
    const clip = clipOf(el);
    if (r.right <= clip.l || r.left >= clip.r || r.bottom <= clip.t || r.top >= clip.b) continue;
    res.interactive++;
    if (r.width + 1e-6 < min || r.height + 1e-6 < min) res.f1.push({ el: name(el), w: +r.width.toFixed(1), h: +r.height.toFixed(1), label: (el.getAttribute("aria-label") || el.textContent || "").trim().slice(0, 30) });
  }
  return res;
}

function focusProbe() {
  // deep active element, its rect, whether a focus indicator paints
  let a = document.activeElement;
  while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement;
  if (!a || a === document.body) return null;
  const r0 = a.getBoundingClientRect();
  // document position: add every scrolled ancestor's offset, so focus
  // scrolling the dialog does not read as moving up the page
  let sx = 0, sy = 0;
  for (let e = a.parentElement || (a.parentNode && a.parentNode.host); e; e = e.parentElement || (e.parentNode && e.parentNode.host)) { sx += e.scrollLeft || 0; sy += e.scrollTop || 0; }
  const r = { left: r0.left + sx, top: r0.top + sy, width: r0.width, height: r0.height };
  const cs = getComputedStyle(a);
  const sig = (c) => [c.outlineStyle, c.outlineWidth, c.outlineColor, c.boxShadow, c.borderColor, c.backgroundColor, c.stroke, c.strokeWidth, c.fill, c.fillOpacity, c.textDecorationLine].join("|");
  const ring = (cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) > 0) || (cs.boxShadow && cs.boxShadow !== "none");
  window.__hpoFocusSig = window.__hpoFocusSig || new Map();
  const id0 = a.__hpoId || (a.__hpoId = Math.random().toString(36).slice(2));
  if (!window.__hpoFocusSig.has(id0)) window.__hpoFocusSig.set(id0, { el: a, focused: sig(cs), ring });
  const cls = a.getAttribute("class");
  return { el: `${a.tagName.toLowerCase()}${cls ? "." + cls.trim().split(/\s+/).join(".") : ""}`, x: r.left, y: r.top, w: r.width, h: r.height, ring, inCard: !!a.closest || true,
    id: a.__hpoId || (a.__hpoId = Math.random().toString(36).slice(2)) };
}
function tabbablesInPage() {
  const card = document.querySelector("#host heatpump-optimizer-card");
  if (!card) return [];
  const root = card.shadowRoot; const dlg = root.querySelector("dialog[open]");
  const scope = dlg || root;
  const up = (e) => e.parentElement || (e.parentNode && e.parentNode.host) || null;
  const out = [];
  for (const el of scope.querySelectorAll("*")) {
    if (!dlg && el.closest("dialog")) continue;
    if (el.tabIndex < 0 || el.disabled) continue;
    const t = el.tagName;
    const natural = ["BUTTON", "INPUT", "SELECT", "TEXTAREA", "SUMMARY"].includes(t) || (t === "A" && el.hasAttribute("href")) || el.hasAttribute("tabindex");
    if (!natural) continue;
    let vis = true; for (let e = el; e; e = up(e)) { if (!(e instanceof Element)) continue; const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden") { vis = false; break; } }
    const r = el.getBoundingClientRect(); if (!vis || r.width < 1 || r.height < 1) continue;
    const cls = el.getAttribute("class");
    out.push({ id: el.__hpoId || (el.__hpoId = Math.random().toString(36).slice(2)), el: `${t.toLowerCase()}${cls ? "." + cls.trim().split(/\s+/).join(".") : ""}` });
  }
  return out;
}


// hover shift: HTML elements (not SVG, not tooltips) that move >0.5px when the
// pointer rests on an interactive element; each target scrolled to centre first
function hoverTargets({ max }) {
  const card = document.querySelector("#host heatpump-optimizer-card");
  if (!card) return 0;
  const root = card.shadowRoot; const dlg = root.querySelector("dialog[open]");
  const scope = dlg || root;
  const SEL = "button, a[href], input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab], [tabindex]:not([tabindex='-1'])";
  const list = [...scope.querySelectorAll(SEL)].filter((e) => (dlg || !e.closest("dialog")) && e.getClientRects().length);
  window.__hpoHover = list.slice(0, max);
  return list.length;
}
function hoverSnap(i) {
  const el = window.__hpoHover[i];
  if (i >= 0) el.scrollIntoView({ block: "center", inline: "nearest" });
  const card = document.querySelector("#host heatpump-optimizer-card");
  const root = card.shadowRoot; const dlg = root.querySelector("dialog[open]");
  const scope = dlg || root;
  const out = [];
  for (const e of scope.querySelectorAll("*")) {
    if (e instanceof SVGElement) continue;
    if (!dlg && e.closest("dialog")) continue;
    if (e.closest("[role=tooltip], .tooltip, .tip, [class*='tooltip']")) { out.push(null); continue; }
    const r = e.getBoundingClientRect();
    out.push(r.width || r.height ? [r.left, r.top, r.width, r.height] : null);
  }
  let r = null;
  if (i >= 0) { const b = el.getBoundingClientRect(); r = { x: b.left + b.width / 2, y: b.top + b.height / 2, ok: b.top >= 0 && b.bottom <= innerHeight && b.left >= 0 && b.right <= innerWidth }; }
  window.__hpoSnap = out;
  return r;
}
function hoverDiff(i) {
  const before = window.__hpoSnap;
  const card = document.querySelector("#host heatpump-optimizer-card");
  const root = card.shadowRoot; const dlg = root.querySelector("dialog[open]");
  const scope = dlg || root;
  const self = window.__hpoHover[i];
  let k = 0, moved = [], maxpx = 0;
  const all = [...scope.querySelectorAll("*")];
  if (all.filter((e) => !(e instanceof SVGElement) && (dlg || !e.closest("dialog"))).length !== before.length) return { restructured: true, moved: [], maxpx: 0 };
  for (const e of all) {
    if (e instanceof SVGElement) continue;
    if (!dlg && e.closest("dialog")) continue;
    const b = before[k++];
    if (!b || e === self || self.contains(e) || e.contains(self)) continue;
    if (e.closest("[role=tooltip], .tooltip, .tip, [class*='tooltip']")) continue;
    const r = e.getBoundingClientRect();
    const d = Math.max(Math.abs(r.left - b[0]), Math.abs(r.top - b[1]), Math.abs(r.width - b[2]), Math.abs(r.height - b[3]));
    if (d > 0.5) { moved.push(e); maxpx = Math.max(maxpx, d); }
  }
  // keep only the outermost moved elements
  const top = moved.filter((e) => !moved.some((o) => o !== e && o.contains(e)));
  const nm = (el) => { const c = el.getAttribute("class"); return `${el.tagName.toLowerCase()}${c ? "." + c.trim().split(/\s+/).join(".") : ""}`; };
  const sc = self.getAttribute("class");
  return { target: `${self.tagName.toLowerCase()}${sc ? "." + sc.trim().split(/\s+/).join(".") : ""}`, moved: top.slice(0, 5).map(nm), n: top.length, maxpx: +maxpx.toFixed(1) };
}

async function runCell(page, cell, errs) {
  errs.length = 0;
  const r = await page.evaluate(async ({ cell, THEMES, FROZEN }) => {
    document.getElementById("theme").textContent = `html{${THEMES[cell.theme]}}`;
    try { localStorage.clear(); } catch (e) {}
    const host = document.getElementById("host");
    host.innerHTML = "";
    const mod = window.__hpoMod || (window.__hpoMod = await import("/states.mjs"));
    const Card = customElements.get("heatpump-optimizer-card");
    if (Card) Card._sharedPatternSeq = 0;
    window.__hpoBuild = (C, states, config, hassExtra) => {
      const c = new C();
      host.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card", ...(config || {}) });
      c.hass = { states, ...(hassExtra || {}), language: cell.lang, themes: { darkMode: cell.theme === "dark" } };
      return c;
    };
    const st = mod.STATES.find((s) => s.name === cell.state);
    const side = { Card, plan: window.__plan, FROZEN, ctx: window, coarseTouch: { on: false }, reducedMotion: { on: false }, store: {} };
    let ret;
    try { ret = await st.drive(side); } catch (e) { return { driveError: String(e && e.stack || e).slice(0, 300) }; }
    if (ret && typeof ret.text === "string" && !(ret instanceof HTMLElement)) {
      // editor_schema: the editor element; render it into the host
      const Editor = customElements.get("heatpump-optimizer-card-editor");
      host.innerHTML = "";
      const e = new Editor(); host.appendChild(e);
      e.setConfig({ type: "custom:heatpump-optimizer-card", hours: 12, series: { solar: false } });
      e.hass = { states: {}, language: cell.lang };
      return { editor: true };
    }
    // only the last built card stays on the page
    const cards = host.querySelectorAll("heatpump-optimizer-card");
    for (let i = 0; i < cards.length - 1; i++) cards[i].remove();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    return { ok: true };
  }, { cell, THEMES, FROZEN });
  if (r.driveError) return { ...cell, driveError: r.driveError, p4: errs.slice() };
  if (r.editor) return { ...cell, editor: true, note: "editor_schema renders the card editor; measured as no card (ha-form absent locally)", p4: errs.slice() };
  await page.waitForTimeout(30);
  if (SHOTS) await page.screenshot({ path: path.join(out, "shots", `${cell.state}-${cell.lang}-${cell.view}-${cell.theme}-${cell.mode}.png`), fullPage: true });
  let m = await page.evaluate(measureInPage, { coarse: cell.mode === "coarse" });
  // hover shift
  const hs = [];
  const nh = await page.evaluate(hoverTargets, { max: HOVER_MAX });
  for (let i = 0; i < Math.min(nh, HOVER_MAX); i++) {
    const pos = await page.evaluate(hoverSnap, i);
    if (!pos || !pos.ok) continue;
    // null control: the same wait with the pointer still away
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    const ctl = await page.evaluate(hoverDiff, i);
    if (ctl.n || ctl.restructured) { m.hoverUnstable = (m.hoverUnstable || 0) + 1; continue; }
    await page.mouse.move(pos.x, pos.y);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    const d = await page.evaluate(hoverDiff, i);
    if (d.n) hs.push(d);
    await page.mouse.move(1, 1);
  }
  m.hs = hs; m.hoverTargets = nh;
  // keyboard
  const tabbables = await page.evaluate(tabbablesInPage);
  const stops = [];
  await page.evaluate(() => { document.activeElement && document.activeElement.blur && document.activeElement.blur(); window.focus(); });
  const maxTabs = Math.min(tabbables.length * 4 + 10, 300);
  for (let i = 0; i < maxTabs; i++) {
    await page.keyboard.press("Tab");
    const f = await page.evaluate(focusProbe);
    if (!f) continue;
    if (stops.length && stops[stops.length - 1].id === f.id) continue; // sub-fields of one control (time inputs)
    if (stops.length && stops[0].id === f.id) break; // wrapped
    stops.push(f);
  }
  // a stop is marked when its focused style differs from its unfocused style
  // (outline, shadow, border, background, svg stroke/fill), measured after blur
  const marked = await page.evaluate(() => {
    let a = document.activeElement;
    while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement;
    if (a && a.blur) a.blur();
    const sig = (c) => [c.outlineStyle, c.outlineWidth, c.outlineColor, c.boxShadow, c.borderColor, c.backgroundColor, c.stroke, c.strokeWidth, c.fill, c.fillOpacity, c.textDecorationLine].join("|");
    const out = {};
    for (const [id, v] of (window.__hpoFocusSig || new Map())) out[id] = v.ring || sig(getComputedStyle(v.el)) !== v.focused;
    return out;
  });
  for (const st of stops) st.ring = marked[st.id] !== undefined ? marked[st.id] : st.ring;
  const reached = new Set(stops.map((s) => s.id));
  const unreached = tabbables.filter((t) => !reached.has(t.id)).map((t) => t.el);
  const noRing = stops.filter((s) => !s.ring).map((s) => s.el);
  let outOfOrder = [];
  for (let i = 1; i < stops.length; i++) {
    const p = stops[i - 1], q = stops[i];
    if (tabbables.length && q.id === tabbables[0].id) continue; // the wrap back to the first
    if (q.y + q.h / 2 < p.y - 4 && !(q.x > p.x + p.w)) outOfOrder.push(`${p.el}@${Math.round(p.x)},${Math.round(p.y)} -> ${q.el}@${Math.round(q.x)},${Math.round(q.y)}`);
  }
  return { ...cell, ...m, tabbables: tabbables.length, stops: stops.length, ...(DEBUG ? { seq: stops.map((x) => `${x.el}@${Math.round(x.x)},${Math.round(x.y)}${x.ring ? '' : '!'}`), tabList: tabbables.map((t) => t.el) } : {}), unreached, noRing: [...new Set(noRing)], outOfOrder, p4: errs.slice() };
}

const LANGS = (opt("langs", "da,de,en,fi,nb,sv")).split(",");
const VIEWS = (opt("views", "375x812,768x1024,1280x800")).split(",").map((v) => v.split("x").map(Number));
const THEMESEL = (opt("themes", "light,dark")).split(",");
const MODES = (opt("modes", "default,reduced,coarse")).split(",");
const JOBS = Number(opt("jobs", "6"));
const SHOTS = argv.includes("--shots");
const DEBUG = argv.includes("--debug");
const HOVER_MAX = Number(opt("hover-max", "40"));
if (SHOTS) fs.mkdirSync(path.join(out, "shots"), { recursive: true });

const browser = await chromium.launch();
const listed = (await (async () => {
  const ctx = await browser.newContext(); const page = await ctx.newPage();
  await route(page); await page.goto("http://hpo.test/index.html");
  const names = await page.evaluate(async () => (await import("/states.mjs")).STATES.map((s) => s.name));
  await ctx.close(); return names;
})());
const STATESEL = opt("states") ? opt("states").split(",") : listed;

async function route(page) {
  await page.route("http://hpo.test/**", (r) => {
    const u = new URL(r.request().url()).pathname;
    if (u === "/index.html") return r.fulfill({ contentType: "text/html", body: INDEX });
    if (u === "/card.js") return r.fulfill({ contentType: "text/javascript", body: cardSrc });
    if (u === "/states.mjs") return r.fulfill({ contentType: "text/javascript", body: statesSrc });
    return r.fulfill({ status: 404, body: "" });
  });
}

const groups = [];
for (const [w, h] of VIEWS) for (const mode of MODES) groups.push({ w, h, mode });
const cells = [];
let done = 0;
const total = groups.length * LANGS.length * THEMESEL.length * STATESEL.length;
const outf = fs.createWriteStream(path.join(out, "cells.jsonl"));
async function runGroup(g) {
  const ctx = await browser.newContext({ viewport: { width: g.w, height: g.h }, deviceScaleFactor: 1,
    hasTouch: g.mode === "coarse", isMobile: false, reducedMotion: g.mode === "reduced" ? "reduce" : "no-preference" });
  await ctx.clock.setFixedTime(FROZEN);
  const errs = [];
  let page;
  const fresh = async () => {
    if (page) await page.close();
    page = await ctx.newPage();
    page.on("console", (m) => { if (m.type() === "error") errs.push(m.text().slice(0, 200)); });
    page.on("pageerror", (e) => errs.push("pageerror: " + String(e.message).slice(0, 200)));
    await route(page);
    await page.goto("http://hpo.test/index.html");
    await page.evaluate((p) => { window.__plan = p; }, plan);
  };
  for (const lang of LANGS) for (const theme of THEMESEL) for (const state of STATESEL) {
    await fresh();
    const cell = { state, lang, view: `${g.w}x${g.h}`, theme, mode: g.mode };
    let r;
    try { r = await runCell(page, cell, errs); } catch (e) { r = { ...cell, harnessError: String(e).slice(0, 300) }; }
    outf.write(JSON.stringify(r) + "\n");
    cells.push(r);
    if (++done % 100 === 0) console.error(`progress ${done}/${total}`);
  }
  await ctx.close();
}
const queue = groups.slice();
await Promise.all(Array.from({ length: Math.min(JOBS, queue.length) }, async () => { while (queue.length) await runGroup(queue.shift()); }));
outf.end();
await browser.close();
const sum = (k) => cells.reduce((a, c) => a + (Array.isArray(c[k]) ? c[k].length : 0), 0);
const cellsWith = (k) => cells.filter((c) => Array.isArray(c[k]) && c[k].length).length;
console.log(`RESULT universe_cells=${total} examined=${cells.length} drive_errors=${cells.filter((c) => c.driveError).length} harness_errors=${cells.filter((c) => c.harnessError).length}`);
for (const k of ["p1", "p1o", "p2", "f1", "unreached", "noRing", "outOfOrder", "p4", "hs"]) console.log(`RESULT ${k}=${sum(k)} cells_with_${k}=${cellsWith(k)}`);
