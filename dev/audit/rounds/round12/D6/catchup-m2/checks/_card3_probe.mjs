import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
import path from "node:path";
import { fileURLToPath } from "node:url";
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../../../../..");
const CARD = path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const NOW = Date.parse("2026-01-15T12:00:00Z"), H = 3600000;
const S = "sensor.heat_pump_optimizer_plan_space_heating", D = "sensor.heat_pump_optimizer_plan_dhw_heating";
const iso = (t) => new Date(t).toISOString();
const fc = Array.from({ length: 192 }, (_, i) => ({ t: iso(NOW + i * 900000), price: 0.5 + (i % 12) / 12, outdoor: 1, room: 21,
  upper: 21.3, lower: 20.6, space_power: (i >= 16 && i < 24) ? 2 : 0, dhw_power: (i >= 40 && i < 46) ? 2 : 0, dhw_temp: 50, price_known: true,
  reason: (i >= 16 && i < 24) ? "cheap_price" : "idle" }));
const states = (extra = {}) => ({
  [S]: { state: "x", attributes: { plan_kind: "space", forecast: fc, manual_plan_window_hours: 20, currency: "SEK", ...extra } },
  [D]: { state: "x", attributes: { plan_kind: "dhw", forecast: fc } },
  "sensor.heat_pump_optimizer_solar_irradiance": { state: "1", attributes: { plan_kind: "solar", forecast: fc.map((p) => ({ t: p.t, ghi: 100 })) } },
});
const topos = JSON.parse(execFileSync("python3", ["-c",
  "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components']\n"
  + "from heatpump_optimizer.topology import describe_setup\n"
  + "B={'topology_layout':'two_tank_4way','two_zone_mode':'on','mixing_valve_mode':'manual','wood_furnace_enabled':True,'wood_tank_top_entity':'sensor.w','buffer_tank_volume':300.0,'dhw_enabled':True}\n"
  + "C={'mixing_valve_mode':'manual','buffer_tank_volume':300.0,'dhw_enabled':True,'topology_layout':'single_tank_valve','two_zone_mode':'off'}\n"
  + "W=dict(C,wood_furnace_enabled=True)\n"
  + "V={'store':C,'novalve':{'topology_layout':'no_valve','buffer_tank_volume':300.0},'small':dict(C,buffer_tank_volume=40.0),'combi':dict(C,dhw_combi_tank_enabled=True,topology_layout='no_valve',mixing_valve_mode='none'),'wood1':W,'coil':dict(B,dhw_wood_coil_enabled=True),'coiloff':dict(W,dhw_wood_coil_enabled=True),'two':B,'rad':dict(C,two_zone_mode='on',lower_floor_emitter='radiators'),'slab':dict(C,two_zone_mode='on')}\n"
  + "print(json.dumps({'two':describe_setup(B),'bare':describe_setup({'topology_layout':'no_valve'}),'variants':{k:describe_setup(v) for k,v in V.items()}}))"], { cwd: repo, encoding: "utf8" }));
const O = {};
const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium" });
async function open({ w = 1100, h = 860, touch = false, reduced = false, cfg = {}, st = states(), expand = true } = {}) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: touch, reducedMotion: reduced ? "reduce" : "no-preference", timezoneId: "UTC" });
  await ctx.clock.setFixedTime(NOW);
  const p = await ctx.newPage();
  await p.goto("about:blank");
  await p.addScriptTag({ path: CARD });
  await p.evaluate(([st, cfg]) => {
    document.body.style.margin = "0";
    const card = document.createElement("heatpump-optimizer-card");
    card.style.display = "block";
    document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card", hours: 48, ...cfg });
    card.hass = { states: st, language: "en", callService: async (...a) => { (window.__calls ||= []).push(a.slice(1, 3)); return {}; }, callWS: async () => ({}) };
    window.__card = card;
  }, [st, cfg]);
  await p.waitForTimeout(60);
  if (expand) { await p.evaluate(() => window.__card._onCardClick({})); await p.waitForTimeout(120); }
  return p;
}
const R = (p, fn, arg) => p.evaluate(fn, arg);
const isOpen = (p) => R(p, () => !!window.__card.shadowRoot.querySelector("dialog[open]"));
const DLG = "dialog[open] .chartwrap svg";
// ---------------------------------------------------------------- dialog, chart, legend
{
  const p = await open({ expand: false });
  O.tile_chips = await R(p, () => window.__card.shadowRoot.querySelectorAll(".chip").length);
  await p.mouse.click(300, 250); await p.waitForTimeout(80);
  O.click_opens = await isOpen(p);
  await p.keyboard.press("Escape"); await p.waitForTimeout(60);
  const esc = !(await isOpen(p));
  await R(p, () => window.__card.shadowRoot.querySelector(".expand, button.expand-btn, [aria-label='Enlarge chart']").click()); await p.waitForTimeout(60);
  const btn = await isOpen(p);
  await R(p, () => window.__card.shadowRoot.querySelector("dialog .close").click()); await p.waitForTimeout(60);
  const x = !(await isOpen(p));
  await R(p, () => window.__card._onCardClick({})); await p.waitForTimeout(60);
  await p.mouse.click(3, 3); await p.waitForTimeout(60);
  O.close = [esc, btn, x, !(await isOpen(p))];
  await R(p, () => window.__card._onCardClick({})); await p.waitForTimeout(100);
  O.svg = await R(p, (q) => { const s = window.__card.shadowRoot.querySelector(q); const r = s.getBoundingClientRect(); return [s.getAttribute("viewBox").split(" ").slice(0, 3).join(" "), s.getAttribute("preserveAspectRatio")]; }, DLG);
  O.tabs = await R(p, () => [...window.__card.shadowRoot.querySelectorAll("dialog[open] [role=tab]")].map((e) => e.textContent.trim()));
  O.labelled = await R(p, () => { const d = window.__card.shadowRoot.querySelector("dialog[open]"); const id = d.getAttribute("aria-labelledby"); return (id ? window.__card.shadowRoot.getElementById(id)?.textContent.trim() : d.getAttribute("aria-label")); });
  const count = () => R(p, (q) => { const r = window.__card.shadowRoot; const s = r.querySelector(q); return { paths: s.querySelectorAll("path").length, open: !!r.querySelector("dialog[open]") }; }, DLG);
  const panelBox = () => R(p, () => JSON.stringify(window.__card._plot && window.__card._plot.panels));
  const before = await count(), pb = await panelBox();
  await R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .chip[data-key=price]").click()); await p.waitForTimeout(60);
  await R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .chip[data-key=solar]").click()); await p.waitForTimeout(60);
  const after = await count();
  O.chip = [after.paths < before.paths, after.open, await R(p, () => window.__card.legend.hidden.price === true)];
  O.role = await R(p, (q) => window.__card.shadowRoot.querySelector(q).getAttribute("role"), DLG);
  O.lane_attrs = await R(p, (q) => { const s = window.__card.shadowRoot.querySelector(q); const l = s.querySelector(".lane[data-channel=space]"), h = s.querySelector(".slot-hit[data-channel=space]"); return [l?.getAttribute("role"), l?.getAttribute("aria-label"), h?.getAttribute("role"), h?.getAttribute("tabindex"), /\d\d:\d\d( [AP]M)?–\d\d:\d\d/.test(h?.getAttribute("aria-label") || "")]; }, DLG);
  O.lane_order = await R(p, (q) => { const s = window.__card.shadowRoot.querySelector(q); return [...new Set([...s.querySelectorAll(".lane")].map((e) => [e.getBoundingClientRect().top, e.dataset.channel]).sort((a, b) => a[0] - b[0]).map((x) => x[1]))]; }, DLG);
  O.ticks = await R(p, (q) => { const s = window.__card.shadowRoot.querySelector(q); return [...s.querySelectorAll("text")].map((t) => t.textContent).filter((t) => /^\d\d(:00)?( ?[AP]M)?$|^\d\d:00$/.test(t)).length; }, DLG);
  await p.context().close();
}
const runs = (p, ch = "space") => R(p, (ch) => window.__card.manual.draft()[ch].map((r) => [(r.start - Date.parse("2026-01-15T12:00:00Z")) / 3600000, (r.end - Date.parse("2026-01-15T12:00:00Z")) / 3600000]), ch);
const box = (p, sel) => R(p, ([q, sel]) => { const e = window.__card.shadowRoot.querySelector(q).querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }, [DLG, sel]);
const hit = ".slot-hit[data-channel=space][data-index='0']";
const menuText = (p) => R(p, () => window.__card.shadowRoot.querySelector(".slot-menu")?.textContent.trim() ?? null);
const focus = (p) => R(p, () => { const a = window.__card.shadowRoot.activeElement; return a ? [a.getAttribute("class") || a.tagName, a.dataset?.channel ?? null] : null; });
const drag = async (p, x, y, x2) => { await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move((x + x2) / 2, y, { steps: 3 }); await p.mouse.move(x2, y, { steps: 3 }); await p.mouse.up(); await p.waitForTimeout(80); };
// ---------------------------------------------------------------- drag, resize, ceiling, menu, keyboard
{
  const p = await open();
  const r0 = await runs(p);
  let b = await box(p, hit);
  await drag(p, b.x + b.w / 2, b.y + b.h / 2, b.x + b.w / 2 + 60);
  const r1 = await runs(p);
  O.move = [r1[0][0] > r0[0][0], Math.abs((r1[0][1] - r1[0][0]) - (r0[0][1] - r0[0][0])) < 0.01];
  b = await box(p, hit);
  await drag(p, b.x + b.w - 2, b.y + b.h / 2, b.x + b.w + 50);
  const r2 = await runs(p);
  O.resize = [r2[0][1] > r1[0][1], Math.abs(r2[0][0] - r1[0][0]) < 0.01];
  b = await box(p, hit);
  await drag(p, b.x + b.w / 2, b.y + b.h / 2, 1095);
  const r3 = await runs(p);
  O.ceiling = [Math.max(...r3.map((r) => r[1])) <= 20.01, Math.max(...r3.map((r) => r[1])) >= 19.5];
  b = await box(p, hit);
  await drag(p, b.x + b.w / 2, b.y + b.h / 2, 2);
  O.past = Math.min(...(await runs(p)).map((r) => r[0])) >= -0.01;
  await R(p, () => { window.__card.manual.reset(); window.__card.render(); }); await p.waitForTimeout(60);
  const lane = await box(p, ".lane[data-channel=space]");
  await p.mouse.click(lane.x + lane.w * 0.3, lane.y + lane.h / 2); await p.waitForTimeout(60);
  O.tap = await menuText(p);
  const reopen = async () => { if (!(await isOpen(p))) { await R(p, () => { window.__card._suppressClick = false; window.__card._onCardClick({}); }); await p.waitForTimeout(100); } };
  await p.keyboard.press("Escape"); await p.waitForTimeout(120);
  O.tap_esc = [(await menuText(p)) === null, await isOpen(p)];
  await reopen();
  b = await box(p, hit);
  await p.mouse.click(b.x + b.w / 2, b.y + b.h / 2, { button: "right" }); await p.waitForTimeout(60);
  O.right = await menuText(p);
  await p.keyboard.press("Escape"); await p.waitForTimeout(120);
  O.right_esc = [(await menuText(p)) === null, await isOpen(p)];
  await reopen();
  const focusHit = () => R(p, ([q, sel]) => window.__card.shadowRoot.querySelector(q).querySelector(sel).focus(), [DLG, hit]);
  await focusHit(); await p.keyboard.press("Enter"); await p.waitForTimeout(60);
  O.kenter = await menuText(p);
  await p.keyboard.press("Escape"); await p.waitForTimeout(60);
  O.kesc_focus = [(await menuText(p)) === null, await focus(p), await isOpen(p)];
  await reopen();
  await focusHit(); await p.keyboard.press("Space"); await p.waitForTimeout(60);
  O.kspace = await menuText(p);
  await p.keyboard.press("Escape"); await p.waitForTimeout(120);
  await reopen();
  await focusHit(); const n0 = (await runs(p)).length; await p.keyboard.press("Delete"); await p.waitForTimeout(80);
  O.kdel = [n0 - (await runs(p)).length, await focus(p)];
  await R(p, () => { window.__card.manual.reset(); window.__card.render(); }); await p.waitForTimeout(60);
  await focusHit(); await p.keyboard.press("Backspace"); await p.waitForTimeout(80);
  O.kback = n0 - (await runs(p)).length;
  const before = await R(p, () => (window.__calls || []).length);
  O.edit_local = before;
  // zoom
  const reset = () => R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .vc-reset").disabled);
  const z0 = await reset();
  const c = await box(p, ".lane[data-channel=space]");
  const prevented = await R(p, (q) => { const s = window.__card.shadowRoot.querySelector(q); return !s.dispatchEvent(new WheelEvent("wheel", { deltaY: 100, bubbles: true, cancelable: true })); }, DLG);
  await R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .vc-in").click()); await p.waitForTimeout(60);
  O.zoom = [z0, prevented, await reset()];
  await R(p, (now) => { const c = window.__card; c.view.range = { start: now, span: 6 * 3600000 }; c.view.renderView(); }, NOW);
  await p.waitForTimeout(80);
  O.zoom_hint = await R(p, () => { const r = window.__card.shadowRoot; return [!!r.querySelector("dialog[open] .wi-viewlimit"), r.querySelector("dialog[open] .wi-viewreset")?.textContent.trim() ?? null, [...r.querySelectorAll("dialog[open] .chartwrap svg text")].some((t) => t.textContent.includes("»"))]; });
  await R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .wi-viewreset")?.click()); await p.waitForTimeout(80);
  O.zoom_back = await reset();
  await p.context().close();
}
// ---------------------------------------------------------------- viewports, touch, reduced motion
{
  const phone = await open({ w: 375, h: 812, touch: true });
  O.phone_legend = await R(phone, () => { const e = window.__card.shadowRoot.querySelector("dialog[open] .legend-chips"); const tops = new Set([...e.children].map((c) => Math.round(c.getBoundingClientRect().top))); return [tops.size, e.scrollWidth > e.clientWidth, getComputedStyle(e).overflowX]; });
  O.touch_ctl = await R(phone, () => getComputedStyle(window.__card.shadowRoot.querySelector("dialog[open] .viewctl")).opacity);
  await phone.context().close();
  const tile = await open({ w: 320, h: 700, expand: false, st: (() => { const s = states(); s[S].attributes.total_energy_kwh = 3; s[S].attributes.total_cost = 4; s[D].attributes.total_energy_kwh = 1; s[D].attributes.total_cost = 1; s["sensor.heat_pump_optimizer_indoor_temperature_optimizer"] = { state: "21", attributes: { unit_of_measurement: "°C", device_class: "temperature" } }; s["sensor.heat_pump_optimizer_cost_current_electricity_price"] = { state: "1", attributes: { unit_of_measurement: "SEK/kWh" } }; return s; })() });
  const tiles = () => R(tile, () => { const t = [...window.__card.shadowRoot.querySelectorAll(".tiles .tile, .tile")].slice(0, 4); return [t.length, new Set(t.map((e) => Math.round(e.getBoundingClientRect().left))).size]; });
  const a = await tiles(); await tile.setViewportSize({ width: 900, height: 700 }); await tile.waitForTimeout(120);
  O.tiles = [...a, ...(await tiles())];
  await tile.context().close();
  for (const reduced of [false, true]) {
    const p = await open({ reduced });
    O[reduced ? "rm_ctl" : "ctl"] = await R(p, () => { const s = getComputedStyle(window.__card.shadowRoot.querySelector("dialog[open] .viewctl")); return [s.opacity, s.transitionDuration.split(",")[0]]; });
    if (!reduced) { await R(p, () => window.__card.shadowRoot.querySelector("dialog[open] .vc-in").focus()); await p.waitForTimeout(400); O.ctl_focus = await R(p, () => getComputedStyle(window.__card.shadowRoot.querySelector("dialog[open] .viewctl")).opacity); }
    await p.context().close();
  }
  const short = await open({ cfg: { hours: 2 } });
  O.short_ctl = await R(short, () => !!window.__card.shadowRoot.querySelector("dialog[open] .viewctl"));
  await short.context().close();
}
// ---------------------------------------------------------------- tooltip
{
  const p = await open();
  const svg = await R(p, (q) => { const r = window.__card.shadowRoot.querySelector(q).getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }, DLG);
  const probe = async (frac) => { await p.mouse.move(svg.x + svg.w * frac, svg.y + svg.h * 0.4); await p.waitForTimeout(80); return R(p, (mx) => { const t = [...window.__card.shadowRoot.querySelectorAll("dialog[open] .tooltip")].find((e) => e.offsetHeight > 0); if (!t) return null; const r = t.getBoundingClientRect(); return { left: r.left, right: r.right, h: r.height, side: r.right <= mx ? "left" : r.left >= mx ? "right" : "over" }; }, svg.x + svg.w * frac); };
  const a = await probe(0.25), b = await probe(0.8);
  O.tt = a && b ? [a.side, b.side, a.h <= svg.h + 1, b.right <= svg.x + svg.w + 1] : null;
  await p.context().close();
}
// ---------------------------------------------------------------- process view
{
  const st = (topo, ents = {}) => { const slots = topo.slots.map((s) => ({ ...s, entity: ents[s.key] ? `sensor.pv_${s.key}` : null })); const x = states({ setup_topology: { ...topo, slots } }); for (const [k, v] of Object.entries(ents)) x[`sensor.pv_${k}`] = { state: String(v[0]), attributes: { unit_of_measurement: v[1] } }; return x; };
  const show = async (s, o = {}) => { const p = await open({ st: s, ...o }); await R(p, () => { const c = window.__card; c.dialog.page = "setup"; c.render(); }); await p.waitForTimeout(80); return p; };
  const text = (p) => R(p, () => { const d = window.__card.shadowRoot.querySelector("dialog[open] .setup-page"); const c = d.cloneNode(true); c.querySelectorAll("style").forEach((e) => e.remove()); return c.textContent.replace(/\s+/g, " "); });
  const toProc = async (p) => { await R(p, () => { const c = window.__card; c.setupView = "process"; c.render(); }); await p.waitForTimeout(150); };
  let p = await show(st(topos.two));
  O.default_setup = await R(p, () => [!!window.__card.shadowRoot.querySelector("dialog[open] .setup-canvas"), [...window.__card.shadowRoot.querySelectorAll("dialog[open] button")].map((b) => b.textContent.trim()).filter((t) => t === "Setup" || t === "Process").length]);
  await toProc(p);
  const t0 = await text(p);
  O.pv_beta = /BETA/.test(t0);
  O.pv_unassigned = [t0.includes("—"), t0.includes("not configured")];
  O.pv_typical = t0.includes("typical plumbing (not configured)");
  O.pv_legend = t0.includes("color: temperature · tee dot: junction · bridge: crossing · arrows & dashes move with flow");
  const tiles = (t) => ["Outdoor", "Heat output", "COP now", "Stored", "Hot water", "Indoor"].map((w) => t.includes(w));
  O.pv_tiles_bare = await R(p, () => [...window.__card.shadowRoot.querySelectorAll("dialog[open] .pv-kpi .tile, dialog[open] .pv-kpi > *")].map((e) => e.firstElementChild?.textContent.trim() || e.textContent.trim()));
  await p.context().close();
  p = await show(st(topos.two, { heat_pump_power_entity: [2, "kW"], heat_pump_thermal_power_entity: [7, "kW"], house_return_temp_entity: [30, "°C"], house_supply_temp_entity: [36, "°C"], buffer_tank_temp_entity: [45, "°C"], outdoor_temp_entity: [-2, "°C"] }));
  await toProc(p);
  O.pv_tiles_full = await R(p, () => [...window.__card.shadowRoot.querySelectorAll("dialog[open] .pv-kpi > *")].map((e) => e.firstElementChild?.textContent.trim() || e.textContent.trim()));
  const t1 = await text(p);
  O.pv_prov = ["measured", "calculated"].map((w) => t1.includes(w));
  O.pv_scroll_desktop = await R(p, () => { const h = [...window.__card.shadowRoot.querySelectorAll("dialog[open] .setup-page *")].find((e) => e.textContent.trim() === "Scroll sideways to inspect the full diagram." && e.children.length === 0); return h ? getComputedStyle(h).display : null; });
  await p.context().close();
  p = await show(st(topos.two), { w: 375, h: 812, touch: true }); await toProc(p);
  O.pv_phone = await R(p, () => { const r = window.__card.shadowRoot; const s = [...r.querySelectorAll("dialog[open] .setup-page svg")].sort((a, b) => b.getBoundingClientRect().width - a.getBoundingClientRect().width)[0]; let e = s.parentElement; while (e && !/auto|scroll/.test(getComputedStyle(e).overflowX)) e = e.parentElement; const h = [...r.querySelectorAll("dialog[open] .setup-page *")].find((n) => n.textContent.trim() === "Scroll sideways to inspect the full diagram." && n.children.length === 0); return [!!e && e.scrollWidth > e.clientWidth, h ? getComputedStyle(h).display !== "none" : false]; });
  await p.context().close();
  p = await show(st(topos.bare)); await toProc(p);
  O.pv_nobuffer = (await text(p)).includes("no buffer configured");
  await p.context().close();
}

// ---------------------------------------------------------------- setup captions from describe_setup
{
  O.setup = {};
  for (const [k, topo] of Object.entries(topos.variants)) {
    const p = await open({ st: states({ setup_topology: topo }), expand: true });
    await R(p, () => { const c = window.__card; c.dialog.page = "setup"; c.render(); }); await p.waitForTimeout(40);
    O.setup[k] = await R(p, () => [...window.__card.shadowRoot.querySelectorAll("dialog[open] .setup-canvas svg text")].map((t) => t.textContent).join(" | "));
    await p.context().close();
  }
}
await browser.close();
console.log("@@" + JSON.stringify(O));
process.exit(0);
