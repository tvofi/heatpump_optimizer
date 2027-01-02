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
  // settled to 14:07 local (13:07Z), two-hour interval; the record says the pump stood still all day; the plan asked 3 kW from 14:00
  const T14 = Z("2027-01-13T13:00:00Z"), clock = { t: Z("2027-01-13T14:55:00Z") };
  const { c, asked } = make({ now: read("two_hours") }, planFrom(T14, 3), clock);
  c._onCardClick({}); await c.dayBar.go(-1); await settle();
  const past = between(c, "space_slots", T14, clock.t);
  console.log("A  Today at 15:55, last settled 14:07. kW drawn between 14:00 and now:", JSON.stringify(past), "| before 14:00 max", Math.max(...between(c, "space_slots", 0, T14)));
  console.log("A  hover 15:00:", hover(c, T14 + H).slice(0, 330));
  console.log("A  anything that says planned or not recorded yet:", /planned|not recorded|recorded to/i.test(dlg(c).replace(/<option[\s\S]*?<\/option>/g, "")), "| asked", asked.join());
}
{
  // asked at 15:58 (through 14:00); the cycle at 16:07 lands a plan from 16:00
  const T14 = Z("2027-01-13T13:00:00Z"), T16 = T14 + 2 * H, clock = { t: T16 - 2 * 60000 };
  const ans = { now: read("two_hours") };
  const { c, asked, hass } = make(ans, planFrom(T14, 3), clock);
  c._onCardClick({}); await c.dayBar.go(-1); await settle();
  for (const m of [8, 10, 12, 14]) {
    clock.t = T16 + m * 60000; ans.now = read("two_hours_next");
    c.hass = { ...hass, states: rig.planStates(planFrom(T16, 3)) }; c.renderForced(); await settle();
    console.log(`B  16:${String(m).padStart(2, "0")}: quarters drawn 14:00 to 16:00:`, between(c, "space_slots", T14, T16).length, "of 8; temperature line straight across:", bridge(c, "house_temp", T14, T16), "| asked", asked.join());
  }
}
{
  // stopped 11:07, back 14:00; first cycle has planned, nothing is settled before 14:30
  const T11 = Z("2027-01-13T10:00:00Z"), T14 = T11 + 3 * H, clock = { t: T14 + 20 * 60000 };
  const { c, asked } = make({ now: read("outage") }, planFrom(T14, 1), clock);
  c._onCardClick({}); await c.dayBar.go(-1); await settle();
  console.log("C  after three hours without Home Assistant, 14:20: rows 11:00 to 14:00:", between(c, "space_slots", T11, T14).length, "; series whose line runs straight across:", c._series.filter((s) => s.lines.some((l) => l.points.some((x, i) => i && l.points[i - 1].t < T11 && x.t >= T14))).map((s) => s.key).join());
  console.log("C  hover 12:30:", hover(c, T11 + 1.5 * H).slice(0, 260));
}
{
  const d = read("tail"), clock = { t: Z("2027-01-13T09:00:00Z") };
  const { c } = make({ now: { ...d, "2027-01-13": { ...d["2027-01-12"], day: "2027-01-13", start: d["2027-01-12"].end, end: "2027-01-13T23:00:00+00:00", space: [], dhw: [], runs: [] } } }, planFrom(Z("2027-01-13T09:00:00Z"), 0), clock);
  c._onCardClick({}); await c.dayBar.go(-1); await c.dayBar.go(-1); await settle();
  console.log("D  hover on the last quarter of a run of 65 min:", hover(c, Z("2027-01-12T00:07:00Z") - 0).slice(0, 420));
}
{
  const T11 = Z("2027-01-13T10:00:00Z"), T14 = T11 + 3 * H, clock = { t: T14 + 20 * 60000 };
  const { c } = make({ now: read("outage") }, planFrom(T14, 1), clock);
  c._onCardClick({}); await c.dayBar.go(-1); await settle();
  const s = c._series.find((x) => x.key === "space_slots");
  const line = s.lines.find((l) => l.points.some((p) => p.t < T11) && l.points.some((p) => p.t >= T14));
  const i = line.points.findIndex((p) => p.t >= T14);
  console.log("C2 the last recorded quarter and the next point:", new Date(line.points[i - 1].t).toISOString(), line.points[i - 1].v, "kW ->", new Date(line.points[i].t).toISOString(), line.points[i].v, "kW");
  const big = dlg(c); const x1 = c._plot.scaleX(T11), x2 = c._plot.scaleX(T14), xm = (x1 + x2) / 2;
  const svg = big.slice(big.indexOf("chartwrap big"));
  const rects = [...svg.matchAll(/<rect [^>]*x="([\d.]+)"[^>]*width="([\d.]+)"[^>]*>/g)].filter((m) => +m[1] < xm && +m[1] + +m[2] > xm && +m[2] < x2 - x1 + 60).map((m) => m[0].slice(0, 150));
  console.log("C2 rects over the middle of the outage:", rects.length, rects.slice(0, 3));
  const paths = [...svg.matchAll(/<path [^>]*d="([^"]+)"[^>]*>/g)].map((m) => m[0]);
  const over = paths.filter((p) => { const d = /d="([^"]+)"/.exec(p)[1]; const xs = [...d.matchAll(/[MLH]\s*([\d.]+)/g)].map((m) => +m[1]); return xs.some((x, k) => k && xs[k - 1] < x1 + 1 && x > x2 - 1); });
  console.log("C2 paths with one stroke over the whole outage:", over.length, over.map((p) => (/class="([^"]+)"/.exec(p) || /stroke="([^"]+)"/.exec(p) || ["", "?"])[1]).join());
}
