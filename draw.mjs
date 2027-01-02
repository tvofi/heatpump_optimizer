// Pictures and measures of the family view. usage: node draw.mjs <card.js> <plan payload> <picture folder>   (PW_FROM: a file beside a node_modules with playwright)
import { readFileSync, mkdirSync } from "node:fs"; import { createRequire } from "node:module"; import path from "node:path";
import { HOMES, home, T0 } from "./homes.mjs";
const { chromium } = createRequire(process.env.PW_FROM || import.meta.url)("playwright");
const CARD = process.argv[2], OUT = process.argv[4]; mkdirSync(OUT, { recursive: true });
const texts = JSON.parse(readFileSync(new URL("./allwell_texts.json", import.meta.url), "utf8")), langs = Object.keys(texts), SIZES = [100, 150, 200], got = {};
const THEME = { light: "--primary-color:#03a9f4;--primary-text-color:#212121;--secondary-text-color:#727272;--primary-background-color:#fafafa;--card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);",
  dark: "--primary-color:#03a9f4;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--primary-background-color:#111111;--card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);" };
const browser = await chromium.launch();
async function open({ lang = "en", text = 100, theme = "light", view = "family", refuse = false }) {
  const ctx = await browser.newContext({ viewport: { width: Number(process.env.W) || 320, height: 568 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2, colorScheme: theme, reducedMotion: "reduce", timezoneId: "Europe/Stockholm" });
  await ctx.clock.setFixedTime(T0); const page = await ctx.newPage(); page.on("pageerror", (e) => console.log("PAGE", e.message));
  await page.setContent(`<!doctype html><html style="${THEME[theme]};-webkit-text-size-adjust:${text}%;text-size-adjust:${text}%;background:var(--primary-background-color)"><head><meta name="viewport" content="width=device-width"></head><body style="margin:8px;font-family:Roboto,'Liberation Sans',Arial,sans-serif;color:var(--primary-text-color)"></body></html>`);
  await page.evaluate(() => customElements.define("ha-card", class extends HTMLElement { constructor() { super(); this.attachShadow({ mode: "open" }).innerHTML = "<style>:host{display:block;background:var(--card-background-color);border-radius:12px;box-sizing:border-box}</style><slot></slot>"; } }));
  await page.addScriptTag({ path: CARD });
  await page.evaluate(([lang, t, darkMode, view, refuse]) => { window.calls = [];
    window.mount = ([states, press]) => { document.body.replaceChildren(); const c = document.createElement("heatpump-optimizer-card"); c.style.display = "block"; document.body.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card", title: "Home", view });
      c.hass = { language: lang, locale: { language: lang }, themes: { darkMode }, states, user: { is_admin: false }, config: { state: "RUNNING" }, localize: () => "", loadBackendTranslation: async () => {}, formatEntityState: (s) => t.state[s.state] || s.state, formatEntityAttributeName: (s, a) => t[a], formatEntityAttributeValue: (s, a) => String(s.attributes[a]),
        callWS: async () => ({ config_entry_id: "e" }), callService: async (...a) => { window.calls.push(a); if (refuse) throw Object.assign(new Error("Unauthorized"), { code: "unauthorized" }); } };
      if (press) c.shadowRoot.querySelector(`[data-fam="${press}"]`).click(); return c; };
    window.measure = (v) => { const k = window.mount(v).shadowRoot.querySelector("ha-card"), box = (e) => e.getBoundingClientRect(), edge = box(k).right, h = (e) => (e ? box(e).height : 0);
      const all = [...k.querySelectorAll("*")].filter((e) => e.tagName !== "STYLE" && box(e).width), b = [...k.querySelectorAll(".fam-btn")], house = k.querySelector(".fam-house"), last = b.at(-1) || k.querySelector(".fam-ans") || house || k;
      const shown = all.filter((e) => !e.children.length).map((e) => e.textContent).join(" "), controls = [...k.querySelectorAll("button,input,[role=button]")];
      return { buttons: b.map((e) => e.dataset.fam).join("+") || "no button", cols: new Set(b.map((e) => Math.round(box(e).left))).size, over: all.filter((e) => box(e).right > edge + 0.5 || (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== "inline")).length,
        total: Math.round(h(k) - h(house)), toLast: Math.round(box(last).bottom - box(k).top - h(house)), low: Math.round(Math.min(...controls.map(h))), label: b[0] ? Math.round(h(b[0].querySelector("span"))) : 0, controls: controls.length,
        leak: (shown.match(/kWh?|SEK|%|\bCOP\b|\/100|öre/g) || []).length, full: k.querySelectorAll("svg.chart,.tiles,.headline,.expand,.status-pill,.boost-strip,.legend").length }; };
  }, [lang, texts[lang], theme === "dark", view, refuse]);
  return { page, ctx, measure: (v) => page.evaluate((x) => window.measure(x), v) };
}
if (process.env.LOOK) { // where everything stands in one home, and what runs past its own box
  for (const text of SIZES) for (const lang of langs) { const p = await open({ lang, text, theme: process.env.DARK ? "dark" : "light" }); const r = await p.page.evaluate((v) => { const k = window.mount(v).shadowRoot.querySelector("ha-card"), box = (e) => e.getBoundingClientRect(), edge = box(k).right, top = box(k).top, house = box(k.querySelector(".fam-house")).height, b = [...k.querySelectorAll(".fam-btn")];
      const say = (e) => `<${e.tagName.toLowerCase()} ${e.getAttribute("class") || ""}> "${e.children.length ? "" : e.textContent.slice(0, 46)}" x${Math.round(box(e).left)} y${Math.round(box(e).top - top)} w${Math.round(box(e).width)} h${Math.round(box(e).height)}`;
      const all = [...k.querySelectorAll("*")].filter((e) => e.tagName !== "STYLE" && box(e).width);
      const rgb = (c) => { const m = c.match(/[\d.]+/g).map(Number), s = c.startsWith("color(") ? 255 : 1; return [m[0] * s, m[1] * s, m[2] * s, m[3] ?? 1]; }, part = (v) => ((v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4), lum = (c) => 0.2126 * part(c[0]) + 0.7152 * part(c[1]) + 0.0722 * part(c[2]);
      const back = (e) => { for (; e; e = e.parentElement || e.getRootNode().host) { const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > 0.99) return c; } return [255, 255, 255]; };
      const low = all.filter((e) => !e.children.length && e.textContent.trim() && !e.closest(".fam-house")).map((e) => { const x = lum(rgb(getComputedStyle(e).color)), y = lum(back(e)); return [(Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05), e.textContent.slice(0, 20)]; }).sort((x, y) => x[0] - y[0])[0];
      return { low, rows: new Set(b.map((e) => Math.round(box(e).top))).size, last: Math.round(box(b.at(-1)).bottom - top - house), all: all.filter((e) => !e.children.length && e.tagName !== "path").map(say),
        past: all.filter((e) => box(e).right > edge + 0.5 || (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== "inline")).map((e) => `${say(e)} text ${e.scrollWidth} in ${e.clientWidth}, past the card ${Math.round(box(e).right - edge)}`) }; }, HOMES[process.env.LOOK]);
    console.log(`${text}% ${lang}: rows ${r.rows}, to last ${r.last}, past ${r.past.length}, lowest contrast ${r.low[0].toFixed(1)} on "${r.low[1]}"`); if (lang === "sv") r.past.forEach((x) => console.log("   past", x)); if (lang === "sv" && process.env.ALL) r.all.forEach((x) => console.log("   ", x)); await p.ctx.close(); }
  await browser.close(); process.exit(0);
}
for (const text of SIZES) for (const lang of langs) { const p = await open({ lang, text }); for (const name of Object.keys(HOMES)) ((got[name] ??= {})[text] ??= []).push([lang, await p.measure(HOMES[name])]); await p.ctx.close(); }
console.log("home | text | height without the house: to the last button, whole card (least-most over six languages)");
for (const name of Object.keys(HOMES)) for (const text of SIZES) { const row = got[name][text], all = (k) => row.map(([, m]) => m[k]), span = (k) => `${Math.min(...all(k))}-${Math.max(...all(k))}`;
  console.log(`${name} | ${text}% | ${row[0][1].buttons} | to last ${span("toLast")} (${row.find(([, m]) => m.toLast === Math.max(...all("toLast")))[0]}) | whole ${span("total")} | columns ${row.map(([l, m]) => l + m.cols).join(" ")} | over ${all("over").join(",")} | lowest control ${Math.min(...all("low"))} | label ${row[0][1].label} | controls ${span("controls")} | leak ${Math.max(...all("leak"))} full ${Math.max(...all("full"))}`); }
{ const p = await open({ view: "full" }); console.log("control, full card:", JSON.stringify(await p.measure(HOMES["one zone, tank"]))); await p.ctx.close(); }
for (const refuse of [false, true]) { const { page, ctx } = await open({ refuse }); // what a press sends, what opens the dialog, how a refusal reads
  console.log(refuse ? "refused:" : "presses:", JSON.stringify(await page.evaluate(async ([one, three]) => { const out = {}, turn = async () => { for (let i = 0; i < 12; i++) await null; }; let c = window.mount([one]); const q = (s) => c.shadowRoot.querySelector(s), said = () => (q(".fam-err") || {}).textContent, sent = () => window.calls.splice(0);
    q(".fam-house").click(); out.houseOpens = !!c.dialog.expanded; q('[data-fam="cold"]').click(); await turn(); out.one = sent(); out.said = said(); q('[data-fam="pause"]').click(); await turn(); out.pause = sent();
    q(".fam-more").click(); out.moreOpens = !!c.dialog.expanded; c = window.mount([three, "cold"]); q('[data-room="g1"]').click(); await turn(); out.room = sent(); q('[data-fam="cold"]').click(); q('[data-room=""]').click(); await turn(); out.wholeHouse = sent(); out.wholeSaid = said(); return out; }, [home(), home({ groups: 3 })]))); await ctx.close(); }
for (const [file, name, o] of [["one-zone", "one zone, tank", {}], ["asked", "asked and wish", {}], ["asked-200", "asked and wish", { text: 200 }], ["rooms-pressed", "three rooms, pressed", {}], ["eight-pressed-150", "eight rooms, pressed", { text: 150 }], ["paused-dark", "paused", { theme: "dark" }], ["no-tank-de-150", "one zone, no tank", { lang: "de", text: 150 }]]) {
  const p = await open(o); await p.measure(HOMES[name]); await p.page.screenshot({ path: path.join(OUT, `${file}.png`), fullPage: true }); await p.ctx.close(); }
await browser.close(); console.log("drawn");
