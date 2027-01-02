// Pictures of the line, and its height in six languages at three widths. Run from the repository root:
// node preview.mjs <the patched card> <plan payload of tests/plan_view.py> <folder for the pictures>
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import path from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright");
const [CARD, PLAN, OUT] = process.argv.slice(2);
const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")));
const texts = JSON.parse(readFileSync(new URL("./texts.json", import.meta.url), "utf8"));
const COMP = "custom_components/heatpump_optimizer";
const issues = Object.fromEntries(Object.keys(texts).map((l) => [l, JSON.parse(readFileSync(`${COMP}/translations/${l}.json`, "utf8")).issues]));
const plan = JSON.parse(readFileSync(PLAN, "utf8"));
const { planStates, setupSensorStates, qaTopologies, DEFAULT_SPACE, DEFAULT_DHW, HOUR } = rig;
// The browser checks' own fixtures, so the pictures show the page the gate looks at.
const gate = readFileSync("tests/card_browser.mjs", "utf8");
const cut = (a, b) => gate.slice(gate.indexOf(a), gate.indexOf(b, gate.indexOf(a)));
const { pageStates, healthPageStates, THEMES } = new Function("planStates", "setupSensorStates", "qaTopologies", "DEFAULT_SPACE", "DEFAULT_DHW", "HOUR",
  cut("const THEMES = {", "const VIEWPORTS") + cut("const NARRATIVE_ITEMS", "/** The own-text contrast unit") + cut("function healthPageStates(", "/** R10-UX-HEALTH items")
  + "return { pageStates, healthPageStates, THEMES };")(planStates, setupSensorStates, qaTopologies, DEFAULT_SPACE, DEFAULT_DHW, HOUR);
const NOW = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const iso = (h) => new Date(NOW + h * HOUR).toISOString();
const base = healthPageStates(pageStates(plan), NOW);
base["sensor.heat_pump_optimizer_predicted_savings"] = { state: "12.34", attributes: { unit_of_measurement: "SEK" } };
base["binary_sensor.heat_pump_optimizer_input_problem"] = { state: "off", last_updated: "t1", attributes: { problems: [], input_ages_minutes: { indoor_temp_entity: 3, outdoor_temp_entity: 6, dhw_temp_entity: 4 } } };
const learning = structuredClone(base["sensor.heat_pump_optimizer_learning_model_status"]);
learning.attributes.heat_loss = { scale: 1.0, samples: 21, learned: false };
learning.attributes.learner_progress = { house: { phase: "counting", progress: 0.42, eta_days: 9.6, samples: 21, samples_needed: 50, waiting_for: null } };
const day = { next_day: [19.2, 21.1], hot_water_ready: iso(4), heating_next: iso(7.5) };
const CASES = {
  well: { state: "well", attributes: day },
  summer: { state: "well", attributes: { next_day: [22.4, 24.0], hot_water_ready: iso(4), heating_next: "resting" } },
  learning: { state: "learning", attributes: { ...day, hot_water_ready: "now", heating_next: "now" } },
  no_room: { state: "room_not_measured", attributes: { hot_water_ready: day.hot_water_ready, heating_next: day.heating_next } },
  cannot_see: { state: "cannot_see", attributes: { because: [{ input: "outdoor_temp_entity" }, { input: "weather_entity" }] } },
  look: { state: "look", attributes: { because: [{ notice: "dhw_legionella_overdue_never", placeholders: {} }], ...day } },
  act_now: { state: "act_now", attributes: { because: [{ notice: "pump_fault_hold", placeholders: {} }] } },
  too_cold: { state: "too_cold", attributes: { because: [{ notice: "house_cold", placeholders: { room: "16.4" } }] } },
  off: { state: "off", attributes: {} },
};
const browser = await chromium.launch();
async function open({ theme, lang = "en", width, height, scale = 1 }) {
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, colorScheme: theme, reducedMotion: "reduce" });
  await ctx.clock.setFixedTime(NOW);
  const page = await ctx.newPage();
  await page.setContent("<!doctype html><html><head></head><body></body></html>");
  // Home Assistant's own element paints the card's ground from inside; a page rule does not reach into the card's shadow root.
  await page.evaluate(() => customElements.define("ha-card", class extends HTMLElement { constructor() { super();
    this.attachShadow({ mode: "open" }).innerHTML = "<style>:host{display:block;background:var(--ha-card-background,var(--card-background-color,white));color:var(--primary-text-color);border-radius:12px}</style><slot></slot>"; } }));
  await page.addScriptTag({ path: CARD });
  await page.evaluate(([css, lang, t, issues, dark]) => {
    const st = document.createElement("style");
    st.textContent = `html{${css};background:var(--primary-background-color)}body{margin:0;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
      `heatpump-optimizer-card{display:block}`;
    document.head.appendChild(st);
    window.hassFor = (states) => ({ language: lang, locale: { language: lang }, themes: { darkMode: dark }, states, user: { is_admin: true },
      loadBackendTranslation: async () => {},
      formatEntityState: (s) => t.state[s.state] || s.state,
      formatEntityAttributeName: (s, a) => t[a],
      formatEntityAttributeValue: (s, a) => s.attributes[a] === "resting" ? t.resting : s.attributes[a] === "now" ? t[a === "heating_next" ? "heating_now" : "water_now"] : String(s.attributes[a]),
      localize: (k, v) => { const m = k.match(/issues\.(.+)\.title$/); return m && issues[m[1]] ? issues[m[1]].title.replace(/\{(\w+)\}/g, (_, n) => (v || {})[n] ?? "") : ""; } });
    window.mount = (box, states, config = {}) => {
      const card = document.createElement("heatpump-optimizer-card");
      box.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card", ...config });
      card.hass = window.hassFor(states);
      card._render();
      return card;
    };
  }, [THEMES[theme], lang, texts[lang], issues[lang], theme === "dark"]);
  return { page, ctx };
}
const statesOf = (key) => ({ ...base, "sensor.heat_pump_optimizer_all_well": { entity_id: "sensor.heat_pump_optimizer_all_well", last_updated: "t1", ...CASES[key] },
  ...(key === "learning" ? { "sensor.heat_pump_optimizer_learning_model_status": learning } : {}) });
// 1. the phone: eight houses side by side, the card's top
for (const theme of ["light", "dark"]) {
  const keys = ["well", "learning", "summer", "no_room", "cannot_see", "look", "act_now", "too_cold"];
  const { page, ctx } = await open({ theme, width: 4 * 390 + 5 * 12, height: 2 * 372 + 3 * 12 });
  const info = await page.evaluate(([all]) => {
    document.body.style.cssText += "display:grid;grid-template-columns:repeat(4,390px);gap:12px;padding:12px";
    return all.map((states) => { const box = document.createElement("div"); box.style.cssText = "height:372px;overflow:hidden;width:390px";
      document.body.appendChild(box); const c = window.mount(box, states);
      const l = c.shadowRoot.querySelector(".all-well"); return l ? [l.dataset.house, Math.round(l.getBoundingClientRect().height)] : null; });
  }, [keys.map(statesOf)]);
  await page.screenshot({ path: `${OUT}/phone-${theme}.png` });
  console.log("phone", theme, JSON.stringify(info)); await ctx.close();
}
// The line between its neighbours and its contrast, measured: header above, figures under it, saving over the whole row.
for (const theme of ["light", "dark"]) for (const width of [320, 390, 900]) {
  const { page, ctx } = await open({ theme, width, height: 900 });
  const rows = await page.evaluate(([all]) => all.map(([key, states]) => {
    const c = window.mount(document.body, states), r = c.shadowRoot, q = (s) => r.querySelector(s), box = (s) => q(s).getBoundingClientRect();
    const rgb = (s) => s.match(/[\d.]+/g).slice(0, 3).map(Number);
    const lum = (v) => { const [a, b, d] = v.map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * a + 0.7152 * b + 0.0722 * d; };
    const ratio = (x, y) => { const [a, b] = [lum(rgb(x)), lum(rgb(y))].sort((m, n) => n - m); return (a + 0.05) / (b + 0.05); };
    const bg = getComputedStyle(q("ha-card")).backgroundColor, css = (s) => getComputedStyle(q(s)).color;
    const out = { key, text: ratio(css(".aw-line"), bg), why: q(".aw-why") ? ratio(css(".aw-why"), bg) : 99, mark: ratio(css(".all-well svg"), bg),
      above: box(".aw-line").top - Math.max(...[...q(".header").children].map((e) => e.getBoundingClientRect().bottom)), below: box(".tiles").top - box(".aw-text").bottom,
      saving: box(".hl-savings").width / box(".hl-stats").width, score: !!q('[data-stat="score"]'), pill: q(".status-pill") ? q(".status-pill").dataset.status : null };
    c.remove(); return out; }), [Object.keys(CASES).map((k) => [k, statesOf(k)])]);
  const low = (k) => Math.min(...rows.map((r) => r[k])).toFixed(1);
  console.log(`line ${theme} ${width}: contrast text ${low("text")}, cause ${low("why")}, mark ${low("mark")} | text to the header above ${low("above")}, to the figures below ${low("below")} px | saving's share of the row ${low("saving")}`
    + ` | score on the front ${rows.some((r) => r.score)} | pill ${[...new Set(rows.map((r) => r.pill))].join(",")}`); await ctx.close();
}
// 2. the desktop, and the dialog's Health page with the score
for (const theme of ["light", "dark"]) {
  const { page, ctx } = await open({ theme, width: 924, height: 660 });
  await page.evaluate(([a]) => { document.body.style.padding = "12px"; window.mount(document.body, a); }, [statesOf("well")]);
  await page.screenshot({ path: `${OUT}/desktop-${theme}.png` }); await ctx.close();
  for (const [size, width, height] of [["phone", 390, 1500], ["desktop", 1100, 1000]]) {
    const o = await open({ theme, width, height });
    const info = await o.page.evaluate(([a]) => { const c = window.mount(document.body, a); c._onCardClick({}); c.dialog.page = "health"; c._render();
      const r = c.shadowRoot, s = r.querySelector("dialog .health-score"), b = r.querySelector("dialog .dlg-body");
      if (s) s.scrollIntoView({ block: "center" });
      return { score: !!s, parts: s ? s.querySelectorAll(".sb-row").length : 0, line: !!r.querySelector("dialog .all-well"), wide: b.scrollWidth - b.clientWidth }; }, [statesOf("cannot_see")]);
    await o.page.screenshot({ path: `${OUT}/health-${size}-${theme}.png` });
    console.log("health", size, theme, JSON.stringify(info)); await o.ctx.close();
  }
}
// 3. six languages, every state, three widths: lines of the sentence, and nothing wider than the card
const worst = {};
for (const lang of Object.keys(texts)) for (const width of [320, 390, 900]) {
  const { page, ctx } = await open({ theme: "light", lang, width, height: 900 });
  const rows = await page.evaluate(([all]) => all.map(([key, states]) => { const c = window.mount(document.body, states), r = c.shadowRoot;
    const l = r.querySelector(".aw-line"), box = r.querySelector(".all-well"); const lh = parseFloat(getComputedStyle(l).lineHeight);
    const out = [key, Math.round(l.getBoundingClientRect().height / lh), Math.round(box.getBoundingClientRect().height), box.scrollWidth - box.clientWidth, l.textContent.length]; c.remove(); return out; }),
  [Object.keys(texts.en.state).map((k) => [k, { ...statesOf("well"), "sensor.heat_pump_optimizer_all_well": { last_updated: "t1", state: k, attributes: ["well", "learning", "away"].includes(k) ? day : {} } }])]);
  const lines = Math.max(...rows.map((r) => r[1])), tall = Math.max(...rows.map((r) => r[2])), over = Math.max(...rows.map((r) => r[3]));
  (worst[width] ??= []).push(`${lang} ${lines} (${rows.find((r) => r[1] === lines)[0]}), ${tall} px, over ${over}`); await ctx.close();
}
for (const [w, r] of Object.entries(worst)) console.log(`width ${w}: lines of the sentence at most, height of the block, cut:`, r.join(" | "));
await browser.close();
