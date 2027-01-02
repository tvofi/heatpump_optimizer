// The real card's end. Appended to the head of tests/card.mjs (rig + build()).
import { spawnSync } from "child_process";
const ha = (rows) => { const r = spawnSync(process.env.HAPY, [process.env.HAEND], { input: JSON.stringify(rows), encoding: "utf8", maxBuffer: 1e9 });
  if (r.status) { console.log(r.stderr); process.exit(3); } return JSON.parse(r.stdout); };
const NOW = "2027-01-02T03:00:00+00:00";
function card(state, config, lang) {
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st["switch.heat_pump_optimizer_away"] = { state: "on", attributes: {} };
  if (state !== undefined) st["datetime.heat_pump_optimizer_away_return"] = { state, attributes: {} };
  const sent = []; const c = build(st);
  c.hass = { states: st, config, language: lang || "en", callService: async (d, s, x) => { sent.push(x.return_time); } };
  c._onCardClick({});
  const m = /data-away-return value="([^"]*)"/.exec(collect(c.shadowRoot).join("\n"));
  return { shown: m ? m[1] : null, type(v) { const f = c.shadowRoot.querySelector(".away-strip input[type=\"datetime-local\"]"); f.value = v; f.dispatchEvent({ type: "change", stopPropagation() {} }); return sent.at(-1); } };
}
const typed = { "Europe/Stockholm": ["2027-01-05T18:00", "2027-07-05T18:00", "2027-01-06T00:00", "2027-01-05T23:59", "2027-10-31T01:30", "2027-10-31T02:00", "2027-10-31T02:30", "2027-10-31T03:00", "2027-03-28T01:59", "2027-03-28T02:00", "2027-03-28T02:30", "2027-03-28T03:00", "2035-08-01T12:15", "2099-12-31T23:45", "2028-02-29T00:00"],
  "America/New_York": ["2027-01-05T18:00", "2027-03-14T02:30", "2027-11-07T01:30", "2027-12-31T23:30"],
  "America/St_Johns": ["2027-01-05T18:00", "2027-03-14T02:30", "2027-07-05T00:15"],
  "Asia/Kolkata": ["2027-01-05T18:00", "2027-03-28T02:30"], "Asia/Kathmandu": ["2027-01-05T18:00", "2027-01-06T00:00"],
  "Pacific/Chatham": ["2027-01-05T18:00", "2027-04-04T03:00", "2027-09-26T03:00"], "Australia/Lord_Howe": ["2027-04-04T01:45", "2027-10-03T02:15"],
  "Pacific/Kiritimati": ["2027-01-05T18:00"], "UTC": ["2027-01-05T18:00"] };
let n = 0, diff = 0;
for (const browser of ["Europe/Stockholm", "America/New_York", "Asia/Tokyo", "Asia/Kathmandu"]) {
  process.env.TZ = browser;
  const rows = Object.entries(typed).flatMap(([z, l]) => l.map((t) => [z, t]));
  const sent = rows.map(([z, t]) => [z, card("unknown", { time_zone: z }).type(t), NOW]);
  const r1 = ha(sent);
  const shown = rows.map(([z], i) => card(r1[i].state, { time_zone: z }).shown);
  const r2 = ha(rows.map(([z], i) => [z, shown[i], NOW]));
  const again = rows.map(([z], i) => card(r2[i].state, { time_zone: z }).shown);
  rows.forEach(([z, t], i) => { n++; const good = shown[i] === t && again[i] === t && r1[i].state === r2[i].state;
    if (!good) { diff++; if (browser === "Europe/Stockholm" || process.env.ALL) console.log(`DIFF ${browser}|${z} typed ${t} sent ${sent[i][1]} stored ${r1[i].stored} state ${r1[i].state} shown ${shown[i]} saved-again ${r2[i].state} shown ${again[i]}`); } });
}
console.log(`roundtrip ${n} cases, ${diff} not identical`);
process.env.TZ = "Asia/Tokyo"; const H = { time_zone: "Europe/Stockholm" };
const say = (k, f) => { let v; try { v = JSON.stringify(f()); } catch (e) { v = "THROWS " + e.name + ": " + e.message; } console.log(k.padEnd(34), v); };
for (const s of ["unknown", "unavailable", "", undefined, "2027-01-05T18:00", "2027-01-05T18:00:00", "2027-01-05T17:00:00Z", "2027-01-05T17:00:00.123456+00:00", "2027-01-05T18:00:00+01:00", "2020-01-01T00:00:00+00:00"]) say("state " + s, () => card(s, H).shown);
say("no config", () => card("2027-01-05T17:00:00+00:00", undefined).shown);
say("config without zone", () => card("2027-01-05T17:00:00+00:00", {}).shown);
say("zone unknown to the browser", () => card("2027-01-05T17:00:00+00:00", { time_zone: "Europe/NoSuchZone" }).shown);
for (const l of ["en", "sv", "de", "fi", "nb", "da", "ar", "th"]) say("lang " + l, () => card("2027-01-05T23:00:00+00:00", H, l).shown);
say("cleared field sends", () => card("2027-01-05T17:00:00+00:00", H).type(""));
console.log("HA on empty / past / junk", JSON.stringify(ha([["Europe/Stockholm", "", NOW], ["Europe/Stockholm", "2026-12-01T10:00", NOW], ["Europe/Stockholm", "x", NOW]])));
process.exit(0);
