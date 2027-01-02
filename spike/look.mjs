// Prototype checks of R13-LOOK-BACK, card side, over the answers measure.py wrote.
// TZ=Europe/Stockholm node spike/look.mjs <tree> <plan payload> <folder of answers>
import fs from "fs";
import path from "path";
const [tree, planFile, dir] = process.argv.slice(2);
const rig = await import(path.join(tree, "tests/card_rig.mjs"));
const src = fs.readFileSync(path.join(tree, rig.CARD_PATH), "utf8");
const read = (name) => JSON.parse(fs.readFileSync(path.join(dir, `${name}.json`), "utf8"));
const fortnight = read("fortnight");
const HOUR = 3600000;
const through = Date.parse(Object.values(fortnight).find((d) => d.through).through);
const now = through + 7 * 60000;
const todayIs = Object.values(fortnight).find((d) => Date.parse(d.start) <= now && now < Date.parse(d.end)).day;
// The plan starts where the record ends.
const raw = JSON.parse(fs.readFileSync(planFile, "utf8"));
const shift = through - Date.parse(raw.space_plan.forecast[0].t);
const plan = JSON.parse(JSON.stringify(raw), (k, v) =>
  (typeof v === "string" && /^\d{4}-\d\d-\d\dT/.test(v) ? new Date(Date.parse(v) + shift).toISOString() : v));
const emptyDay = (day) => ({ ...fortnight["2026-11-29"], day,
  start: new Date(Date.parse(`${day}T00:00+01:00`)).toISOString(), end: new Date(Date.parse(`${day}T00:00+01:00`) + 24 * HOUR).toISOString() });

function make({ answers = fortnight, refuse = false, entries = 1, registry = true, states, today = todayIs, at = now } = {}) {
  const box = rig.makeCardContext();
  const saved = [];
  box.ctx.Date = rig.frozenDateClass(Date, at);
  box.ctx.Blob = class { constructor(parts) { this.text = parts.join(""); } };
  box.ctx.URL = { createObjectURL: (b) => { saved.push(b.text); return "blob:x"; }, revokeObjectURL() {} };
  box.ctx.setTimeout = (f, ms) => (ms > 1000 ? 0 : setTimeout(f, ms));
  const Card = rig.loadCard(box.ctx, src);
  const asked = [];
  const state = { refuse };
  const hass = {
    user: { is_admin: false },
    callWS: async (m) => { if (!registry) throw new Error("no registry"); return { config_entry_id: "e1" }; },
    callApi: async (m, p) => { throw new Error(`the recorder was asked: ${p}`); },
    callService: async (domain, service, data, target, notify, answer) => {
      asked.push(data.day || "today");
      if (state.refuse) throw new Error("refused");
      const day = data.day || today;
      const d = answers[day] || emptyDay(day);
      return { response: { days: Object.fromEntries(Array.from({ length: entries }, (_, i) => [`e${i + 1}`, d])) } };
    },
  };
  const c = rig.buildCard(Card, states || rig.planStates(plan), {}, hass);
  return { c, asked, saved, state, box };
}
const html = (c) => rig.collect(c.shadowRoot).join("\n");
const dialogHtml = (c) => { const h = html(c); return h.slice(h.indexOf("<dialog")); };
const bar = (c) => (/<div class="daybar">[\s\S]*?<\/div>/.exec(dialogHtml(c)) || [""])[0].replace(/<[^>]+>/g, "|").replace(/\s+/g, " ").replace(/(\| ?)+/g, "| ").trim();
const points = (c, key) => { const s = c._series.find((x) => x.key === key); return s ? s.lines.flatMap((l) => l.points.map((p) => [p.t, p.v, l.field])) : []; };
const keys = (c) => c._series.filter((s) => s.hasData).map((s) => s.key);
const bad = (c) => (html(c).match(/NaN|undefined|Infinity/g) || []).length;
const say = (...a) => console.log(...a);
const ok = (name, cond, extra = "") => say(cond ? "ok  " : "FAIL", name, extra);
const hover = (c, t) => {
  const svgs = c.shadowRoot.querySelectorAll(".chartwrap svg");
  c._onPointerMove({ currentTarget: svgs[svgs.length - 1], clientX: c._plot.scaleX(t) });
  return rig.collect(c.shadowRoot).filter((h) => h.includes("tt-")).pop() || "";
};
const plain = (h) => h.replace(/<\/(div|li|span)>/g, " / ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();

{
  const { c, asked } = make();
  ok("the inline card asks for nothing and has no day bar", asked.length === 0 && !html(c).includes("daybar"));
  c._onCardClick({});
  ok("the large view's plan has the bar and asks for nothing", asked.length === 0 && bar(c).includes("The plan"), bar(c));
  const planKeys = keys(c);
  await c.dayBar.go(-1);
  say("today:", bar(c));
  ok("one question", asked.join() === "today");
  const w = [c._plot.windowStart, c._plot.windowEnd].map((t) => new Date(t).toISOString());
  ok("midnight to midnight", w[0] === fortnight[todayIs].start.replace("+00:00", ".000Z") && w[1] === fortnight[todayIs].end.replace("+00:00", ".000Z"), w.join(" "));
  const t = points(c, "space_slots").map((p) => p[0]);
  ok("record then plan, no instant twice, no step missed", new Set(t).size === t.length && t.every((x, i) => !i || x - t[i - 1] === 900000), `${t.length} points`);
  say("series of the plan", planKeys.join(), "; of today", keys(c).join());
  let steps = 0;
  const names = [];
  for (; steps < 30; steps++) {
    const back = c.shadowRoot.querySelector(".day-back");
    if (/<button[^>]*class="day-act day-back"[^>]* disabled/.test(dialogHtml(c))) break;
    await c.dayBar.go(-1);
    names.push(c.dayBar.day);
    const d = fortnight[c.dayBar.day];
    const drawn = points(c, "space_slots").map((p) => p[1]);
    if (JSON.stringify(drawn) !== JSON.stringify(d.space.map((r) => r.space_power)) || bad(c)) say("FAIL drawn as answered", d.day, drawn.length, bad(c));
  }
  ok("fourteen days back, each drawn as it was answered, then the arrow is off", true, `${steps} steps to ${names.at(-1)}; asked ${asked.length}`);
  say("oldest:", bar(c));
  await c.dayBar.go(1); const n = asked.length;
  ok("a settled day is not asked twice", n === asked.length && asked.length === steps + 1, String(asked.length));
  while (c.dayBar.day) await c.dayBar.go(1);
  ok("forward ends at the plan", bar(c).includes("The plan") && c.view.range === null);
  c.dialog.onDialogClose();
  ok("what the pan cannot reach is dropped with the dialog", c.histSource.days.size <= 4, String(c.histSource.days.size));
}
{
  const { c } = make(); c._onCardClick({});
  await c.dayBar.go(-1); await c.dayBar.go(-1);
  const d = fortnight[c.dayBar.day];
  const idle = d.space.find((r) => r.reason === "idle_dearer" && r.space_power < 0.1), runs = d.space.find((r) => r.space_power > 1);
  say("hover, idle:", plain(hover(c, Date.parse(idle.t))).slice(0, 1200));
  say("hover, running:", plain(hover(c, Date.parse(runs.t))).slice(0, 1200));
  c.view.zoom(0.5, null); await new Promise((r) => setTimeout(r, 40));
  ok("zoom stays inside the day", c._plot.windowStart >= Date.parse(d.start) && c._plot.windowEnd <= Date.parse(d.end) && c._plot.windowEnd - c._plot.windowStart < 24 * HOUR);
  const big = dialogHtml(c);
  ok("nothing of now on a past day", !big.includes("boost-row") && !big.includes("whatif") && !/class="tiles/.test(big), "");
}
{
  const { c, asked, saved } = make(); c._onCardClick({});
  await c.dayBar.go(-1); await c.dayBar.go(-1);
  const press = (sel) => c.shadowRoot.querySelectorAll(sel).forEach((el) => (el._listeners.click || []).forEach((f) => f({ stopPropagation() {}, preventDefault() {}, currentTarget: el })));
  press(".day-save");
  ok("the sentence and the text come before the file", dialogHtml(c).includes("Read it before you share it") && dialogHtml(c).includes("day-text") && !saved.length);
  press(".day-file");
  ok("the file is the service's answer", saved.length === 1 && saved[0] === JSON.stringify(fortnight[c.dayBar.day]), `${(saved[0] || "").length} bytes`);
}
{
  const { c, asked } = make(); c._onCardClick({});
  c.view.panBy(-30 * HOUR); for (let i = 0; i < 8; i++) await new Promise((r) => setTimeout(r, 20));
  const t = points(c, "space_slots").map((p) => p[0]);
  ok("the pan back reads the same record", asked.join() === `today,${Object.keys(fortnight).filter((k) => k < todayIs).sort().at(-1)}` && t.every((x, i) => !i || x - t[i - 1] === 900000), `${asked.join()}; ${t.length} points, from ${new Date(t[0]).toISOString()}`);
  ok("one scale across the pan", !!c._series && !bad(c));
  c.view.panBy(-400 * HOUR); for (let i = 0; i < 8; i++) await new Promise((r) => setTimeout(r, 20));
  ok("the pan stops at 48 h", Math.abs(c._plot.windowStart - (now - 48 * HOUR)) < 1000, asked.join());
}
{
  // Looked at five minutes before a new plan: the answer is young, yet the plan has moved two quarters on.
  const back = (o, ms) => JSON.parse(JSON.stringify(o), (k, v) => (typeof v === "string" && /^\d{4}-\d\d-\d\dT/.test(v) ? new Date(Date.parse(v) - ms).toISOString() : v));
  const full = fortnight[todayIs];
  const older = { ...full, through: new Date(through - 1800000).toISOString(), space: full.space.slice(0, -2), dhw: full.dhw.slice(0, -2) };
  const answers = { ...fortnight, [todayIs]: older };
  const { c, asked, box } = make({ answers, states: rig.planStates(back(plan, 1800000)), at: now - 300000 });
  c._onCardClick({}); await c.dayBar.go(-1);
  const line = () => points(c, "space_slots").map((p) => p[0]).filter((x, i, a) => i < a.length - 1);
  const whole = (t) => t.every((x, i) => !i || x - t[i - 1] === 900000);
  const first = line();
  // Rule 3: older.through is through - 30 min while the clock is at through + 2 min
  // (clock quarter = through), so those two unsettled quarters stay empty before the plan
  // with explicit null spacer rows breaking every series across the gap and "not known yet" on hover.
  const firstGapBroken = ["price", "dhw_slots", "space_slots", "outdoor", "dhw_temp", "house_temp"].every(
    (k) => (c._series.find((x) => x.key === k) || { lines: [] }).lines.length >= 2
  );
  const gapHover = plain(hover(c, through - 900000));
  const firstRule3Gap = !whole(first) && !first.some((x) => x >= through - 1800000 && x < through) &&
    firstGapBroken && c.histSource.modeAt(through - 900000) === "not known yet" && gapHover.includes("not known yet");
  answers[todayIs] = full; box.ctx.Date = rig.frozenDateClass(Date, now);
  c.hass = { ...c._hass, states: rig.planStates(plan) };
  for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 20));
  ok("a new plan asks again for today, once, leaving rule 3 gap before and none after", firstRule3Gap && whole(line()) && asked.join() === "today,today", `${asked.join()}; ${line().length} steps; broken=${firstGapBroken}; hover=${gapHover}`);
}
{
  const { c } = make(); c._onCardClick({});
  const held = Object.values(c).find((v) => v && typeof v === "object" && typeof v.draft === "function");
  const draft = held.draft(); held.dirty = true; const text = JSON.stringify(draft);
  await c.dayBar.go(-1); await c.dayBar.go(-1); await c.dayBar.go(1); await c.dayBar.go(1);
  ok("an unsaved try waits while a day is looked at", held.dirty === true && held.draft() === draft && JSON.stringify(draft) === text && c.dayBar.day === null);
}
for (const [file, day, label] of [["hole", "2026-12-01", "three hours missing"], ["change_October", "2026-10-25", "25 hours"], ["change_March", "2027-03-28", "23 hours"], ["from_0920_on", "2026-12-01", "recorded from 09:20"]]) {
  const d = read(file);
  const at = Date.parse(d.end) + 30 * 60000 + 9 * HOUR;
  const { c } = make({ answers: { [day]: d, x: d }, today: new Date(Date.parse(`${day}T12:00Z`) + 24 * HOUR).toISOString().slice(0, 10), at });
  c._onCardClick({}); await c.dayBar.go(-1); await c.dayBar.go(-1);
  const sp = c._series.find((s) => s.key === "space_slots");
  const pts = points(c, "space_slots");
  ok(label, c.dayBar.day === day && !bad(c) && (c._plot.windowEnd - c._plot.windowStart) / HOUR === (Date.parse(d.end) - Date.parse(d.start)) / HOUR, `window ${(c._plot.windowEnd - c._plot.windowStart) / HOUR} h, ${pts.length} points in ${sp.lines.length} stretches | ${bar(c)}`);
}
for (const file of fs.readdirSync(dir).filter((f) => f.startsWith("house_")).sort()) {
  const d = JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));
  const at = Date.parse(d.end) + 9 * HOUR;
  const { c } = make({ answers: { [d.day]: d }, today: new Date(Date.parse(`${d.day}T12:00Z`) + 24 * HOUR).toISOString().slice(0, 10), at });
  c._onCardClick({}); await c.dayBar.go(-1); await c.dayBar.go(-1);
  say(file.padEnd(40), bad(c) ? "FAIL" : "ok", keys(c).join(), "|", bar(c).split("|").slice(-3).join("|"));
}
{
  const { c } = make({ today: "2026-12-20", at: Date.parse("2026-12-20T09:00Z") }); c._onCardClick({});
  await c.dayBar.go(-1);
  ok("an empty day is a sentence and no chart", dialogHtml(c).includes("Nothing was recorded on this day") && !dialogHtml(c).includes("<svg class=\"chart") && !/0[.,]0/.test(bar(c)), bar(c));
}
{
  const none = rig.planStates(plan);
  for (const st of Object.values(none)) st.attributes.forecast = [];
  const { c } = make({ states: none }); c._onCardClick({}); c.dialog.page = "plan"; c._render();
  await c.dayBar.go(-1); await c.dayBar.go(-1);
  ok("a day opens with no plan today", points(c, "space_slots").length === 96 && dialogHtml(c).includes("chartwrap big"), bar(c).slice(0, 60));
}
{
  const { c, asked, state } = make({ refuse: true }); c._onCardClick({});
  await c.dayBar.go(-1);
  ok("a refused question leaves the plan and says so", c.dayBar.day === null && dialogHtml(c).includes("The past could not be read"), bar(c));
  state.refuse = false; await c.dayBar.go(-1);
  ok("and the next press asks again", c.dayBar.day === todayIs && !dialogHtml(c).includes("could not be read"));
}
{
  const { c } = make({ entries: 2, registry: false }); c._onCardClick({});
  await c.dayBar.go(-1);
  ok("two houses and no entry: no day rather than the other house's", c.dayBar.day === null);
}
