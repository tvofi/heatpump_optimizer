// review harness tail: appended to the lane's own fixtures
import { writeFileSync as W } from "node:fs";
const OUT = process.env.LR_OUT, CARDS = { head: process.env.LR_HEAD, base: process.env.LR_BASE };
const NOWT = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const receipts = (cur, k) => ({ state: "100.00", attributes: { unit_of_measurement: cur,
  savings_months: [
    { month: "2026-01", baseline_sek: 8000 * k, actual_sek: 6520 * k, savings_sek: 1480 * k, savings_pct: 18.5, estimated: false },
    { month: "2026-02", baseline_sek: 800 * k, actual_sek: 812 * k, savings_sek: -12 * k, savings_pct: -1.5, estimated: true }],
  receipts: [{ month: "2026-01", lines: { spot: { kwh: 12380, sek: 4980 * k }, grid_fee: { kwh: 12380, sek: 740 * k }, capacity: { kwh: 0, sek: 400 * k } },
    basis: ["spot", "grid_fee", "capacity"], total_sek: 6120 * k, capacity_peak_kw: 5.8, compressor_starts: 212,
    reasons: { scheduled: { kwh: 200, sek: 960 * k }, cheap_price: { kwh: 900, sek: 3120 * k }, boost: { kwh: 30, sek: 21 * k }, comfort_mode: { kwh: 20, sek: 14 * k }, system_identification: { kwh: 10, sek: 7 * k }, untagged: { kwh: 5, sek: 3 * k } } }],
  plan_replay: { day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15,
    room: Array.from({ length: 97 }, (_, i) => 21 - 0.01 * i), cost: Array.from({ length: 97 }, (_, i) => 0.5 * i * k),
    measured: { t: [6, 12, 24], room: [20.7, 20.4, 20.0], cost: [13 * k, 25 * k, 50 * k] } } } });
function scen(name) {
  let st = structuredClone(healthPageStates(pageStates(plan), NOWT));
  const cur = { eur: "EUR", huf: "HUF" }[name] || "SEK", k = { eur: 0.09, huf: 35 }[name] || 1;
  delete st["sensor.heat_pump_optimizer_plan_monthly_savings"];
  st["sensor.heat_pump_optimizer_monthly_savings"] = receipts(cur, k);
  st["sensor.heat_pump_optimizer_predicted_savings"] = { state: String(1234.5 * k), attributes: { unit_of_measurement: cur } };
  if (k !== 1) for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) {
    const a = st[id].attributes; a.price_unit = `${cur}/kWh`; a.currency = cur;
    for (const f of ["total_cost"]) if (a[f] != null) a[f] *= k;
    a.forecast = a.forecast.map((p) => ({ ...p, price: p.price * k }));
  }
  if (name === "degf") st["sensor.heat_pump_optimizer_indoor_temperature_optimizer"] = { state: "69.6", attributes: { device_class: "temperature", unit_of_measurement: "°F" } };
  if (name === "bare") { for (const id of Object.keys(st)) if (![DEFAULT_SPACE].includes(id)) delete st[id]; }
  return st;
}
const PROFILES = {
  en: { language: "en" }, en24: { language: "en", locale: { language: "en", number_format: "language", time_format: "24" } },
  enspace: { language: "en", locale: { language: "en", number_format: "space_comma", time_format: "12" } },
  sv: { language: "sv", locale: { language: "sv", number_format: "language", time_format: "language" } },
  de: { language: "de", locale: { language: "de", number_format: "language", time_format: "language" } },
  de12: { language: "de", locale: { language: "de", number_format: "language", time_format: "12" } },
  fi: { language: "fi", locale: { language: "fi", number_format: "language", time_format: "language" } },
  da: { language: "da", locale: { language: "da", number_format: "language", time_format: "language" } },
};
PROFILES.en12 = { language: "en", locale: { language: "en", number_format: "language", time_format: "12" } };
const MATCH = { light: ["light", false], dark: ["dark", true], dvl: ["dark", false], lvd: ["light", true], custom: ["custom", true] };
THEMES.custom = THEMES.dark.replace("--card-background-color:#1c1c1c", "--card-background-color:#12324a").replace("--primary-text-color:#e1e1e1", "--primary-text-color:#ffe9b0");
const jobs = (process.env.LR_JOBS || "").split(";").filter(Boolean).map((j) => j.split(","));
const b2 = await chromium.launch();
const report = [];
for (const [which, src] of Object.entries(CARDS)) {
  if (!src) continue;
  for (const [sc, prof, theme, width, views] of jobs) {
    const [vars, dark] = MATCH[theme];
    const ctx = await b2.newContext({ viewport: { width: +width, height: 1000 }, deviceScaleFactor: 1, reducedMotion: "reduce", timezoneId: "Europe/Stockholm" });
    await ctx.clock.setFixedTime(NOWT);
    const page = await ctx.newPage();
    const errs = []; page.on("pageerror", (e) => errs.push(String(e).slice(0, 200)));
    for (const view of views.split("+")) {
      await page.setContent("<!doctype html><html><head></head><body></body></html>");
      await page.addScriptTag({ path: src });
      const proc = view === "process";
      await page.evaluate(([css, st, dark, view, profile, proc]) => {
        const s = document.createElement("style");
        s.textContent = `html{${css};background:var(--primary-background-color)}body{margin:0;padding:8px;font-family:"DejaVu Sans",Roboto,sans-serif;color:var(--primary-text-color)}ha-card{display:block;background:var(--card-background-color);border-radius:12px;border:1px solid var(--divider-color)}heatpump-optimizer-card{display:block}`;
        document.head.appendChild(s);
        const c = document.createElement(proc ? "heatpump-optimizer-process-card" : "heatpump-optimizer-card");
        document.body.appendChild(c);
        c.setConfig({ type: "custom:heatpump-optimizer-card", ...(proc ? {} : { what_if: true }) });
        c.hass = { states: st, themes: { darkMode: dark }, user: { is_admin: true }, config: {}, ...profile };
                if (!proc && view !== "tile") { c._onCardClick({}); c.dialog.page = view; c._render(); }
        for (const h of c.shadowRoot.querySelectorAll("ha-card")) h.style.cssText = "display:block;height:auto;background:var(--card-background-color);border-radius:12px;border:1px solid var(--divider-color);color:var(--primary-text-color)";
        window.__card = c;
      }, [THEMES[vars], proc ? processCardStates(plan) : scen(sc), dark, view, PROFILES[prof], proc]);
      await page.waitForTimeout(200);
      const m = await page.evaluate((tile) => {
        const root = window.__card.shadowRoot, scope = tile ? root : root.querySelector("dialog[open]");
        if (!scope) return { none: true };
        const vw = document.documentElement.clientWidth, over = [], clip = [], lap = [], texts = [];
        for (const el of scope.querySelectorAll("*")) {
          if (tile && el.closest("dialog")) continue;
          const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
          if (!own.length || !el.getClientRects().length || el.tagName === "STYLE" || el.tagName === "title") continue;
          const r = el.getBoundingClientRect(), t = el.textContent.trim().replace(/\s+/g, " ").slice(0, 60);
          texts.push(t);
          if (r.right > vw + 1 || r.left < -1) over.push(`${t} [${Math.round(r.left)}..${Math.round(r.right)}]`);
          const cs = getComputedStyle(el);
          if (!el.closest("svg") && el.scrollWidth > el.clientWidth + 1 && cs.overflowX !== "visible" && cs.display !== "inline") clip.push(t);
        }
        for (const svg of scope.querySelectorAll("svg")) {
          const ts = [...svg.querySelectorAll("text")].filter((t) => t.textContent.trim() && getComputedStyle(t).visibility !== "hidden").map((t) => [t.textContent, t.getBoundingClientRect()]);
          const sr = svg.getBoundingClientRect();
          for (const [t, r] of ts) if (r.left < sr.left - 1 || r.right > sr.right + 1) clip.push(`svg-edge ${t}`);
          for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
            const [a, b] = [ts[i][1], ts[j][1]];
            const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
            if (ox > 1 && oy > 3) lap.push(`${ts[i][0]} x ${ts[j][0]} (${ox.toFixed(0)}x${oy.toFixed(0)})`);
          }
        }
        return { over, clip, lap, texts };
      }, view === "tile" || proc);
      const id = `${which}-${sc}-${prof}-${theme}-${width}-${view}`;
      await page.screenshot({ path: `${OUT}/${id}.png`, fullPage: true });
      report.push({ id, errs: errs.splice(0), ...m });
    }
    await ctx.close();
  }
}
await b2.close();
W(`${OUT}/report.json`, JSON.stringify(report, null, 1));
for (const r of report) console.log(r.id, r.none ? "NO DIALOG" : `over ${r.over.length} clip ${r.clip.length} lap ${r.lap.length} err ${r.errs.length}`);
process.exit(0);
