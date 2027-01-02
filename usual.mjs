import fs from "fs"; import path from "path";
const [tree, dir] = process.argv.slice(2);
const rig = await import(path.join(tree, "tests/card_rig.mjs"));
const src = fs.readFileSync(path.join(tree, rig.CARD_PATH), "utf8");
const read = (n) => JSON.parse(fs.readFileSync(path.join(dir, `${n}.json`), "utf8"));
const H = 3600000, Q = 900000, Z = (s) => Date.parse(s);
const planFrom = (t0, kw, n = 96) => { const mk = (i) => ({ t: new Date(t0 + i * Q).toISOString(), price: 1.25, price_known: true, outdoor: 1, reason: kw ? "cheap_hours" : "idle", pv_surplus: null, heat_price: 0.4 });
  return { space_plan: { slots: [], total_energy_kwh: 1, total_cost: 1, active_now: false, forecast: Array.from({ length: n }, (_, i) => ({ ...mk(i), space_power: kw, room: 20.0, upper: 20.0, lower: 20.0 })) },
    dhw_plan: { slots: [], total_energy_kwh: 1, total_cost: 1, active_now: false, forecast: Array.from({ length: n }, (_, i) => ({ ...mk(i), dhw_power: 0, dhw_temp: 48, dhw_temp_lo: null, dhw_temp_hi: null })) } }; };
function make(answers, plan, clock) {
  const box = rig.makeCardContext();
  box.ctx.Date = class extends Date { constructor(...a) { super(...(a.length ? a : [clock.t])); } static now() { return clock.t; } };
  box.ctx.setTimeout = (f, ms) => (ms > 1000 ? 0 : setTimeout(f, ms));
  const Card = rig.loadCard(box.ctx, src); const asked = [];
  const hass = { user: { is_admin: false }, callWS: async () => ({ config_entry_id: "e1" }), callApi: async (m, p) => { throw new Error("recorder " + p); },
    callService: async (_d, _s, data) => { asked.push(`${data.day || "today"}@${new Date(clock.t).toISOString().slice(11, 16)}`); return { response: { days: { e1: answers.now[data.day || "2027-01-13"] } } }; } };
  const c = rig.buildCard(Card, rig.planStates(plan), {}, hass);
  return { c, asked, hass };
}
const pts = (c, k) => { const s = c._series.find((x) => x.key === k); return s ? s.lines.map((l) => [l.field, l.points]) : []; };
const between = (c, k, a, b) => pts(c, k).flatMap(([f, p]) => p.filter((x) => x.t >= a && x.t < b).map((x) => x.v));
const bridge = (c, k, a, b) => pts(c, k).some(([f, p]) => p.some((x, i) => i && p[i - 1].t < a && x.t >= b));
const settle = async () => { for (let i = 0; i < 8; i++) await new Promise((r) => setTimeout(r, 15)); };
const plain = (h) => h.replace(/<\/(div|li|span)>/g, " / ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const hover = (c, t) => { const s = c.shadowRoot.querySelectorAll(".chartwrap svg"); c._onPointerMove({ currentTarget: s[s.length - 1], clientX: c._plot.scaleX(t) }); return plain(rig.collect(c.shadowRoot).filter((h) => h.includes("tt-")).pop() || ""); };
const dlg = (c) => { const h = rig.collect(c.shadowRoot).join("\n"); return h.slice(h.indexOf("<dialog")); };
{
  // the usual interval: settled to 14:07, the next settlement is due at 14:37; the pump stood still all day, the plan asked 3 kW from 14:00
  const T14 = Z("2027-01-13T13:00:00Z");
  for (const min of [8, 20, 36]) {
    const { c } = make({ now: read("two_hours") }, planFrom(T14, 3), { t: T14 + min * 60000 });
    c._onCardClick({}); await c.dayBar.go(-1); await settle();
    const s = c._series.find((x) => x.key === "space_slots"); const left = s.lines.flatMap((l) => l.points).filter((p) => p.t >= T14 && p.t + Q <= T14 + min * 60000);
    console.log("K  30 min interval, clock 14:" + String(min).padStart(2, "0") + ": whole quarters left of the clock drawn from the plan:", left.map((p) => new Date(p.t + H).toISOString().slice(11, 16) + " " + p.v + " kW").join(", ") || "none");
  }
}
