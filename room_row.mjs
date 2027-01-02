// The room row of the card, drawn: room_row.mjs <card.js> <plan payload> <out folder> <lang>...
// Four pictures of the card with a wish (light and dark, desktop and phone), and per theme one of the row in each of its states.
// CHROME names a headless browser to use; PLAYWRIGHT_FROM names a file beside a node_modules that has playwright. Rows are checked too: nothing wider than its card.
import { mkdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url)("playwright");
const [src, payload, out, ...langs] = process.argv.slice(2);
const plan = JSON.parse(readFileSync(payload, "utf8"));
mkdirSync(out, { recursive: true });
const T0 = Date.parse(plan.space_plan.forecast[0].t);
const at = (h) => new Date(T0 + h * 3600e3).toISOString();
const THEMES = {
  light: "--primary-color:#03a9f4;--primary-text-color:#212121;--secondary-text-color:#727272;--primary-background-color:#fafafa;--card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;",
  dark: "--primary-color:#03a9f4;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--primary-background-color:#111111;--card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;",
};
const asked = (o) => ({ asked_temperature: 23, asked_of: "house", asked_until: at(10), asked_waits_for: null, asked_calculating: false,
  asked_reached_at: at(7.75), asked_cost: 8, scheduled_temperature: 21, asked_ends: { tonight: at(10), tomorrow_morning: at(19) }, ...o });
const house = (a) => ({ "button.heat_pump_optimizer_too_cold": a || {}, "button.heat_pump_optimizer_too_warm": a || {} });
const rooms = (list) => Object.fromEntries(list.flatMap(([id, name, a]) => ["cold", "warm"].map((w) => [`button.heat_pump_optimizer_too_${w}_zone_${id}`, { ...a, friendly_name: `Too ${w}: ${name}` }])));
const shortBath = { asked_temperature: 22.5, asked_stopped_room: "Bath", asked_stopped_at: 20.8, asked_stopped_by: "Living room", asked_stopped_max: 25 };
const CASES = [
  ["nothing asked", house()],
  ["turned to 23 on the thermostat, no end named", house(asked({}))],
  ["just pressed", house(asked({ asked_calculating: true, asked_reached_at: undefined, asked_cost: undefined }))],
  ["pressed on a third day", house(asked({ asked_temperature: 22, asked_cost: 3.4, asked_again: true }))],
  ["Always", house(asked({ asked_until: null, asked_cost: 16.2 }))],
  ["cooler until morning", house(asked({ asked_temperature: 19, asked_until: at(19), asked_reached_at: at(3), asked_cost: -4.1 }))],
  ["there only after the end", house(asked({ asked_temperature: 22.5, asked_reached_at: at(10.5), asked_late: true, asked_cost: 9.7 }))],
  ["stopped by a valve set by hand", house(asked({ asked_stopped_at: 21, asked_stopped_by: "valve", asked_reached_at: at(9.75), asked_cost: 5.1 }))],
  ["away", house(asked({ asked_until: null, asked_waits_for: "away", asked_reached_at: undefined, asked_cost: undefined }))],
  ["rooms, one asked", rooms([["living", "Living room", asked({ asked_temperature: 22.5, asked_of: "zone_living" })], ["office", "Office", {}], ["bath", "Bath", {}]])],
  ["rooms, the house asked, a small radiator in the bath", rooms([["living", "Living room"], ["office", "Office"], ["bath", "Bath"]].map(([id, name]) => [id, name, asked({ ...shortBath, asked_reached_at: at(4.5), asked_cost: 1.8 })]))],
  ["two floors, one over its warmest", house(asked({ asked_reached_at: at(6), asked_over: "lower", asked_over_at: 25.4, asked_cost: 8.1 }))],
];
const states = (buttons) => {
  const st = {
    "sensor.heat_pump_optimizer_plan_space_heating": { state: "ok", attributes: { ...plan.space_plan, plan_kind: "space" } },
    "sensor.heat_pump_optimizer_plan_dhw_heating": { state: "ok", attributes: { ...plan.dhw_plan, plan_kind: "dhw" } },
    "switch.heat_pump_optimizer_optimizer_active": { entity_id: "switch.heat_pump_optimizer_optimizer_active", state: "on", attributes: { mode: "auto" } },
    "button.other_pump_too_cold_zone_attic": { state: "unknown", attributes: { friendly_name: "Too cold: another heat pump's attic" } },
    "switch.heat_pump_optimizer_dhw_boost": { state: "off", attributes: {} }, "switch.heat_pump_optimizer_boost_space": { state: "off", attributes: {} },
  };
  for (const [id, attributes] of Object.entries(buttons)) st[id] = { entity_id: id, state: "unknown", attributes };
  return st;
};
const browser = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
const wide = [];
for (const lang of langs.length ? langs : ["en"]) for (const theme of ["light", "dark"]) for (const width of [900, 375]) {
  const ctx = await browser.newContext({ viewport: { width: width + 16, height: 900 }, colorScheme: theme, reducedMotion: "reduce", hasTouch: width < 500, isMobile: width < 500, deviceScaleFactor: 2 });
  await ctx.clock.setFixedTime(T0);
  const page = await ctx.newPage();
  page.on("pageerror", (e) => console.log("PAGE", e.message));
  const mount = async (cases, only) => {
    await page.goto("about:blank");
    await page.setContent('<!doctype html><meta name="viewport" content="width=device-width"><body></body>');
    await page.addScriptTag({ path: src });
    await page.evaluate(([css, list, lang, dark, only, width]) => {
      const style = document.createElement("style");
      style.textContent = `html{${css};background:var(--primary-background-color)}body{margin:0;padding:8px;font-family:Roboto,Arial,sans-serif;color:var(--primary-text-color)}`
        + `ha-card{display:block;background:var(--card-background-color);border-radius:12px;border:1px solid var(--divider-color)}heatpump-optimizer-card{display:block;width:${width}px}h4{margin:10px 4px 4px;font-weight:500;font-size:12px;opacity:.7}`;
      document.head.appendChild(style);
      for (const [name, st] of list) {
        if (only) { const h = document.createElement("h4"); h.textContent = name; document.body.appendChild(h); }
        const card = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(card);
        card.setConfig({ type: "custom:heatpump-optimizer-card" });
        card.hass = { states: st, language: lang, themes: { darkMode: dark }, callService() {} };
        if (only) {
          const sheet = new CSSStyleSheet();
          sheet.replaceSync("ha-card > *:not(.room-strip):not(style) { display: none !important } ha-card { padding: 2px 12px !important; height: auto !important; min-height: 0 !important }");
          card.shadowRoot.adoptedStyleSheets = [sheet];
        }
      }
    }, [THEMES[theme], cases, lang, theme === "dark", only, width]);
    await page.waitForTimeout(80);
    wide.push(...await page.evaluate((tag) => [...document.querySelectorAll("heatpump-optimizer-card")].flatMap((c) => {
      const edge = c.getBoundingClientRect().right;
      return [...c.shadowRoot.querySelectorAll(".room-strip *")].filter((e) => e.getBoundingClientRect().right > edge + 0.5).map((e) => `${tag}: ${e.className} ${e.textContent.slice(0, 30)}`);
    }), `${lang} ${theme} ${width}`));
  };
  const name = `${lang}-${theme}-${width > 500 ? "desktop" : "phone"}`;
  await mount([["card", states(CASES[1][1])]], false);
  await page.screenshot({ path: path.join(out, `card-${name}.png`), fullPage: false });
  await mount([["card", states(CASES[10][1])]], false);
  await page.screenshot({ path: path.join(out, `rooms-${name}.png`), fullPage: false });
  await mount(CASES.map(([n, b]) => [n, states(b)]), true);
  await page.screenshot({ path: path.join(out, `row-${name}.png`), fullPage: true });
  await ctx.close();
}
await browser.close();
console.log("wider than the card:", wide.length, wide.slice(0, 5));
