const SRC = process.env.LR_SRC, TAG = process.env.LR_TAG, OUT = process.env.LR_OUT;
const NOWT = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const mk = (cur, k) => { const st = structuredClone(pageStates(plan)); delete st["sensor.heat_pump_optimizer_plan_monthly_savings"];
  st["sensor.heat_pump_optimizer_monthly_savings"] = { state: "100.00", attributes: { unit_of_measurement: cur,
   savings_months: [{ month: "2026-01", baseline_sek: 800*k, actual_sek: 652*k, savings_sek: 148*k, savings_pct: 18.5, estimated: false }],
   receipts: [{ month: "2026-01", lines: { spot: { kwh: 1238, sek: 498*k }, grid_fee: { kwh: 1238, sek: 74*k }, capacity: { kwh: 0, sek: 40*k } }, basis: ["spot","grid_fee","capacity"], total_sek: 612*k, capacity_peak_kw: 5.8, compressor_starts: 212, reasons: { cheap_price: { kwh: 900, sek: 312*k } } }],
   plan_replay: { day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15, room: Array.from({length:97},(_,i)=>21-0.01*i), cost: Array.from({length:97},(_,i)=>0.5*i*k), measured: { t:[6,12,24], room:[20.7,20.4,20], cost:[13*k,25*k,50*k] } } } };
  return st; };
const b2 = await chromium.launch();
for (const width of (process.env.LR_W || "320,360,375,390").split(",").map(Number)) for (const [lang, cur, k] of [["en","SEK",1],["sv","SEK",1],["de","EUR",.1],["fi","EUR",.1],["nb","NOK",1],["da","DKK",1],["en","HUF",35]]) {
  const ctx = await b2.newContext({ viewport: { width, height: 1000 }, reducedMotion: "reduce", timezoneId: "Europe/Stockholm" });
  await ctx.clock.setFixedTime(NOWT); const page = await ctx.newPage();
  await page.setContent(`<!doctype html><style>html{${THEMES.light}}body{margin:0;padding:8px;font-family:Roboto,sans-serif;color:var(--primary-text-color)}</style>`);
  await page.addScriptTag({ path: SRC });
  await page.evaluate(([st, lang]) => { const c = document.createElement("heatpump-optimizer-card"); document.body.appendChild(c); c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: st, language: lang, themes: { darkMode: false } }; c._onCardClick({}); c.dialog.page = "savings"; c._render(); window.__c = c; }, [mk(cur, k), lang]);
  await page.waitForTimeout(150);
  const r = await page.evaluate(() => { const d = window.__c.shadowRoot.querySelector("dialog[open]"); const body = d.querySelector(".dlg-body"), t = d.querySelector(".receipt-table");
    const br = body.getBoundingClientRect(); const cells = [...t.querySelectorAll("td.num,th.num")].filter((e) => e.textContent.trim()); const rng = document.createRange();
    const right = Math.max(...cells.map((e) => { rng.selectNodeContents(e); return rng.getBoundingClientRect().right; }));
    const cut = cells.filter((e) => { rng.selectNodeContents(e); return rng.getBoundingClientRect().right > br.left + body.clientWidth; }).map((e) => e.textContent);
    const ts = [...d.querySelectorAll(".replay > svg text")].slice(-5).map((e) => [e.textContent, e.getBoundingClientRect()]);
    const gaps = ts.slice(1).map((x, i) => +(x[1].left - ts[i][1].right).toFixed(1));
    return { font: document.fonts.check("12px Roboto"), ox: getComputedStyle(body).overflowX, scrollW: body.scrollWidth, clientW: body.clientWidth, past: +(right - br.left - body.clientWidth).toFixed(1), cut: cut, of: cells.length, gaps, labels: ts.map((x) => x[0]).join("|") }; });
  console.log(TAG, width, lang, cur, JSON.stringify(r));
  if (width === 375 && OUT) { await page.evaluate(() => { const d = window.__c.shadowRoot.querySelector("dialog[open]"); d.querySelector(".replay").scrollIntoView(); }); await page.screenshot({ path: `${OUT}/${TAG}-${lang}-${cur}.png` }); }
  await ctx.close();
}
await b2.close(); process.exit(0);
