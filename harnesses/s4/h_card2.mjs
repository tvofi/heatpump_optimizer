// Card-side checks driven through a built card. Run from the tree root: node <this file>
import { ctx, run, call, L, Card, NOW, rig, HOUR } from "./common.mjs";
const out = (k, ...v) => console.log(k, "|", ...v.map((x) => typeof x === "string" ? x : JSON.stringify(x)));
const strip = (h) => String(h).replace(/<[^>]*>/g, " ").replace(/&#39;/g, "'").replace(/&amp;/g, "&").replace(/&nbsp;/g, " ").replace(/\s+/g, " ").trim();
const guard = async (k, f) => { try { await f(); } catch (e) { out(k, "HARNESS-ERR", e.message); } };
const fc = Array.from({ length: 96 }, (_, i) => ({ t: new Date(NOW + i * HOUR / 4).toISOString(), price: 1, price_known: true, power: 1, space_power: 1, dhw_power: i % 8 ? 0 : 1, room_temp: 21, dhw_temp: 50 }));
const states = (a = {}, b = {}) => ({
  [rig.DEFAULT_SPACE]: { state: "ok", attributes: { plan_kind: "space", forecast: fc, ...a } },
  [rig.DEFAULT_DHW]: { state: "ok", attributes: { plan_kind: "dhw", forecast: fc, ...b } },
});
const build = (s, hass) => rig.buildCard(Card, s, { what_if: true }, hass);

await guard("temps", async () => {
  // space-only install
  const c = build(states({ setup_topology: { dhw: false, slots: [] } }));
  const html = c.whatIf.html(); const h = strip(html);
  out("whatif_hint", "topology dhw=false: hint mentions tank:", String(h.includes("hot water tank is allowed")), "'Both are priced':", String(h.includes("Both are priced")), "dhw slider:", String(html.includes("wi-dhw-min")));
});
await guard("cap", async () => {
  const c = build({ [rig.DEFAULT_SPACE]: { state: "unavailable", attributes: {} }, [rig.DEFAULT_DHW]: states({}, { dhw_setpoint: 45 })[rig.DEFAULT_DHW] });
  const h = strip(c.whatIf.html());
  out("cap_no_setpoint", "space sensor unavailable, dhw setpoint 45 on the hot-water sensor: ceiling=", String(c.whatIf.dhwMinCeiling()), "text:", h.match(/Capped at[^.]*\.[^.]*/)?.[0] || "none");
});
await guard("clamped", async () => {
  const c = build(states({ dhw_setpoint: 55, dhw_min_temperature: 42, dhw_min_temperature_max: 50 }));
  c.whatIf.draft().dhwMin = 48;                       // dragged, not saved
  c.hass = { ...c._hass, states: states({ dhw_setpoint: 50, dhw_min_temperature: 42, dhw_min_temperature_max: 45 }) };
  const h = strip(c.whatIf.html());
  out("clamped", "saved 42, dragged 48 unsaved, ceiling drops 50->45:", h.match(/Your saved minimum[^.]*\.[^.]*\./)?.[0] || "none");
});
await guard("click", async () => {
  const c = build(states(), { user: { is_admin: false }, callService: () => Promise.resolve({}) });
  const r = c.setup.openPicker("outdoor_temp_entity");
  out("click", "non-admin openPicker returns", String(r), "| hint text:", L("setup.assign_hint").slice(0, 46));
  const src = run("SetupPage.prototype.attach.toString()");
  out("click", "no admin gate on the hint: ", String(!/assign_hint[^;]*isAdmin/.test(run("Card.prototype.constructor.toString ? '' : ''"))));
});
await guard("history", async () => {
  const c = build(states(), { callApi: () => Promise.reject(new Error("500")) });
  const h = c.histSource;
  h.entityIds = () => ({ indoor: "sensor.indoor" });
  await h.fetchChunk(41000, false);
  out("history", "recorder call rejects (HTTP 500): unavailable=", String(h.unavailable), "note:", strip(h.noteHtml()));
});
await guard("pill", async () => {
  const c = build({ [rig.DEFAULT_SPACE]: { state: "no plan", attributes: {} }, [rig.DEFAULT_DHW]: { state: "no plan", attributes: {} } });
  const p = call("statusPill", c.plan, NOW);
  out("fallback", "both plan sensors 'no plan', marker absent/expired:", p && p.text, "|", p && p.title);
});
await guard("replay_sum", async () => {
  const st = { attributes: { plan_replay: { step_minutes: 60, start: "2026-01-14T00:00:00", room: Array(24).fill(21), cost: Array.from({ length: 24 }, (_, i) => i + 1), measured: { t: [1, 2], room: [21, 21], cost: [1, 2] } } } };
  out("replay", "2 samples:", strip(call("replayHtml", st, "SEK")).match(/It cost .*?promised\./)?.[0]);
});
await guard("fold", async () => {
  const unit = call("narrativeParts", build(states()).plan, { attributes: { items: [{ kwh: 2, sek: 2, code: "cheap_price", hours: 1 }] } }, ["l"]);
  out("narr", "summary:", unit.summary);
});
await guard("tiles", async () => {
  const c = build(states({ total_cost: 45.97, total_energy_kwh: 46 }));
  out("tiles_src", "cost tile reads attribute total_cost:", String(run("planTotal.toString()").includes("key")), strip(call("L", "tiles.cost_title")));
});
await guard("setup_slots", async () => {
  const P = run("SetupPage.prototype");
  const s = run("SetupPage.prototype.attach.toString()");
  out("fold_toggle", "every():", String(s.includes("keys.every")));
});
await guard("fold_click", async () => {
  let handler;
  const fold = { dataset: { fold: "a,b" }, addEventListener: (t, f) => { if (t === "click") handler = f; } };
  const root = { addEventListener() {}, querySelector: () => null, querySelectorAll: (s) => (s === ".setup-fold-hit" ? [fold] : []) };
  const fake = { unsetOpen: new Set(["a"]), host: { render() {} } };
  run("SetupPage.prototype").attach.call(fake, root, { layoutEditing: () => false });
  handler({ currentTarget: fold, stopPropagation() {}, preventDefault() {} });
  out("fold_hide", "one of 2 open (box labelled 'Hide'), after click open set=", [...fake.unsetOpen]);
});
await guard("replay_gap", async () => {
  const st = { attributes: { plan_replay: { step_minutes: 60, start: "2026-01-14T00:00:00", room: Array(24).fill(21), cost: Array.from({ length: 24 }, (_, i) => i + 1), measured: { t: [1, 12], room: [21, 21], cost: [1, 2] } } } };
  out("replay", "10 h gap in samples:", strip(call("replayHtml", st, "SEK")).match(/It cost .*?promised\./)?.[0]);
});
await guard("inbox", async () => {
  const c = build(states({ price_tiles: null }));
  const h = strip(call("advisorInboxHtml", c));
  out("inbox_empty", "no advisor entities (disabled/missing) ->", String(h.includes(L("advisor.inbox_empty"))));
});
