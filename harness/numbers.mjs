// numbers: raw figures beside formatted ones, axis figures past the drawing's edge, setup rows past their box -- in Roboto
const SRC = process.env.LR_SRC, TAG = process.env.LR_TAG, OUT = process.env.LR_OUT;
const NOWT = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const mk = (k, cur) => { const st = structuredClone(healthPageStates(pageStates(plan), NOWT)); delete st["sensor.heat_pump_optimizer_plan_monthly_savings"];
  st["sensor.heat_pump_optimizer_monthly_savings"] = { state: "100.00", attributes: { unit_of_measurement: cur, savings_months: [{ month: "2026-01", baseline_sek: 800*k, actual_sek: 652*k, savings_sek: 148*k, savings_pct: 18.5, estimated: false }], receipts: [{ month: "2026-01", lines: { spot: { kwh: 1238, sek: 498*k } }, basis: ["spot"], total_sek: 498*k, reasons: {} }],
   plan_replay: { day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15, room: Array.from({length:97},(_,i)=>21-0.01*i), cost: Array.from({length:97},(_,i)=>0.5*i*k), measured: { t:[6,12,24], room:[20.7,20.4,20], cost:[13*k,25*k,50*k] } } } };
  const t = st["sensor.heat_pump_optimizer_optimization_score"].attributes.price_tiles; for (const v of Object.values(t)) v.monthly_cost_delta *= k;
  for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) st[id].attributes.currency = cur, st[id].attributes.price_unit = `${cur}/kWh`;
  return st; };
const b2 = await chromium.launch();
const go = async (name, width, st, profile, view, read) => {
  const ctx = await b2.newContext({ viewport: { width, height: 1000 }, reducedMotion: "reduce", timezoneId: "Europe/Stockholm" });
  await ctx.clock.setFixedTime(NOWT); const page = await ctx.newPage();
  await page.setContent(`<!doctype html><style>html{${THEMES.light}}body{margin:0;padding:8px;font-family:Roboto,sans-serif;color:var(--primary-text-color)}</style>`);
  await page.addScriptTag({ path: SRC });
  await page.evaluate(([st, p, view]) => { const c = document.createElement("heatpump-optimizer-card"); document.body.appendChild(c); c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: st, themes: { darkMode: false }, user: { is_admin: true }, ...p }; c._onCardClick({}); c.dialog.page = view; c._render(); window.__c = c; }, [st, profile, view]);
  await page.waitForTimeout(150);
  console.log(TAG, name, width, JSON.stringify(await page.evaluate(read)));
  if (OUT) await page.screenshot({ path: `${OUT}/${TAG}-${name}-${width}.png` });
  await ctx.close();
};
const loc = (language, number_format = "language", time_format = "language") => ({ language, locale: { language, number_format, time_format } });
const edge = () => { const s = window.__c.shadowRoot.querySelector("dialog[open] .replay > svg"), l = s.getBoundingClientRect().left;
  return [...s.querySelectorAll("text")].map((t) => [t.textContent, +(t.getBoundingClientRect().left - l).toFixed(1)]).filter((x) => x[1] < 3); };
const adv = () => [...window.__c.shadowRoot.querySelectorAll("dialog[open] .fact-inbox-row")].slice(0, 1).map((e) => e.textContent.replace(/\s+/g, " "));
const gains = () => (window.__c.shadowRoot.querySelector('dialog[open] [data-model-row="gains"] .fact-sub') || {}).textContent;
const setup = () => { const out = []; for (const s of window.__c.shadowRoot.querySelectorAll("dialog[open] svg")) { const rects = [...s.querySelectorAll("rect")].map((r) => r.getBoundingClientRect()).filter((r) => r.width > 120);
  for (const t of s.querySelectorAll("text")) { const b = t.getBoundingClientRect(); const box = rects.filter((r) => b.top >= r.top - 2 && b.bottom <= r.bottom + 2 && b.left >= r.left - 1 && b.left <= r.right).sort((a, c) => c.width - a.width)[0];
    if (box && b.right > box.right + 0.5) out.push(`${t.textContent} +${(b.right - box.right).toFixed(1)}`); } } return out; };
for (const k of [35, 300]) for (const w of [375, 1100]) await go(`replay-huf-x${k}`, w, mk(k, "HUF"), loc("fi"), "savings", edge);
await go("advisor-huf", 375, mk(35, "HUF"), loc("en"), "advisor", adv);
for (const t of ["language", "12"]) await go(`gains-de-${t}`, 375, mk(1, "EUR"), loc("de", "language", t), "health", gains);
for (const l of ["en", "sv", "de", "fi", "nb", "da"]) for (const w of [375, 1100]) await go(`setup-${l}`, w, mk(1, "SEK"), loc(l), "setup", setup);
await b2.close(); process.exit(0);
