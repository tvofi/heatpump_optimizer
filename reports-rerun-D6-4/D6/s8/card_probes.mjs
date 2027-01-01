// D6-s8 (round 13): drive the shipped card in tests/card_rig.mjs's DOM stub; one PROBE line per sentence checked.
// Run: node dev/audit/rounds/round13/D6/s8/card_probes.mjs [--perturb]   (from the repository root)
// --perturb edits the card source in memory only: statusPill asks comfort/boost before the first-solve wait.
import fs from "node:fs"; import vm from "node:vm";
import { makeCardContext, loadCard, buildCard, collect } from "../../../../../../tests/card_rig.mjs";
let src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
if (process.argv.includes("--perturb")) {
  const had = 'if (startupPhase(plan) === "first_solve") {';
  if (!src.includes(had)) throw new Error("perturbation target moved");
  src = src.replace(had, 'if (startupPhase(plan) === "first_solve" && optimizerMode(plan) !== "comfort") {');
}
const log = console.log; console.log = () => {}; console.info = () => {};
const rig = makeCardContext(); const Card = loadCard(rig.ctx, src);
const g = (e, v) => { rig.ctx.__v = v; return vm.runInContext(e, rig.ctx); };
const L = (k) => g(`L(${JSON.stringify(k)})`);
const probe = (name, holds, value) => log(`PROBE ${name}\t${JSON.stringify({ holds: !!holds, value: String(value) })}`);
const STEP = 9e5, t0 = Date.now() - Date.now() % STEP, iso = (m) => new Date(m).toISOString();
const S = "sensor.heat_pump_optimizer_plan_space_heating", H = "sensor.heat_pump_optimizer_plan_dhw_heating";
const fc = (over = {}) => Array.from({ length: 96 }, (_, i) => ({ t: iso(t0 + i * STEP), price: 2 - i / 100, price_known: true, outdoor: 0,
  space_power: 0, room: 21, dhw_power: 0, dhw_temp: 50, dhw_temp_lo: 49, dhw_temp_hi: 51, ...(typeof over === "function" ? over(i) : over) }));
const plan = (o = {}) => ({
  [S]: { state: o.state || "1 slots planned", attributes: { plan_kind: "space", forecast: fc(o.fc), slots: [], active_now: false, currency: "SEK", ...(o.space || {}) } },
  [H]: { state: o.state || "1 slots planned", attributes: { plan_kind: "dhw", forecast: fc(o.fc), slots: [], active_now: false, currency: "SEK" } },
  "sensor.heat_pump_optimizer_last_optimization": { state: iso(Date.now() - 6e4), attributes: {} }, ...(o.more || {}) });
const pillOf = (states) => { const c = buildCard(Card, states, {}, { config: { state: "RUNNING" } }); return g("statusPill(__v, Date.now())", c.plan); };

// Header pill: the table's stated order puts "Comfort ... running without a plan" and "Fallback" above "Planning...".
{
  const slots = [{ key: "heat_pump_switch_entity", entity: "switch.hp" }];
  const pending = { first_solve_pending_since: iso(Date.now() - 6e4), first_solve_pending_bound_s: 1800 };
  const sw = { "switch.heat_pump_optimizer_optimizer_active": { state: "on", attributes: { mode: "comfort" } } };
  const both = pillOf(plan({ state: "no plan", space: { setup_topology: { slots }, ...pending }, more: sw }));
  const ctl = pillOf(plan({ state: "no plan", space: { setup_topology: { slots } }, more: sw }));
  probe("pill_order", both && both.key === "unplanned" && ctl && ctl.key === "unplanned",
    `comfort mode, supply switch, first solve pending: ${both && both.text}; not pending: ${ctl && ctl.text}`);
}
// Boost row: the pressed pill's own text while the boost starts.
{
  const strip = g("Object.create(BoostStrip.prototype)"); strip.pending = { space: { minutes: 120 } }; strip.errors = {}; 
  const html = g("__v._rowHtml(BOOST_ROWS.find((r) => r.channel === 'space'), { state: 'off', attributes: {} }, null, 'starting', Date.now(), false, '')", strip);
  const pressed = (/boost-pill busy[^>]*>([^<]*)</.exec(html) || [])[1];
  probe("boost_starting", pressed === L("boost.starting"), `pressed pill reads "${pressed}"; "${L("boost.starting")}" is a note after the pills: ${html.includes(`<span class="boost-note">${L("boost.starting")}`)}`);
}
// Why a step is idle: a planned draw of 0.08 kW against 0 and 0.2 kW.
{
  const len = (p) => { const f = fc((i) => i === 2 ? { space_power: p } : {});
    return g("idleWhyHtml(__v.rows, { space: __v.f, dhw: [], dhwMin: 45, priceUnit: 'SEK' })", { f, rows: [{ field: "space_power", value: p, t: t0 + 2 * STEP, reason: null }] }).length; };
  const v = [0, 0.04, 0.08, 0.2].map((p) => [p, len(p) > 0]);
  probe("idle_threshold", v[2][1] && !v[3][1], `idle explanation shown at kW: ${v.map(([p, x]) => `${p}=${x}`).join(", ")}`);
}
probe("undo_label", L("whatif.undo_changes") === "Undo", `the draft's button reads "${L("whatif.undo_changes")}"`);
probe("optin_heading", L("advisor.optin_heading") === "More advice, once turned on", `the section's heading reads "${L("advisor.optin_heading")}"`);
probe("lane_aria", L("slots.lane_aria").includes("Press Enter to add a slot"), `the lane's spoken label is "${L("slots.lane_aria")}"`);
// Zero-width band.
{
  const svg = (over) => { const c = buildCard(Card, plan({ fc: over }), {}, { config: { state: "RUNNING" } });
    const h = collect(c.shadowRoot || c).join(""); return (h.match(/data-key="dhw_temp"/g) || []).length; };
  const wide = svg({}), zero = svg({ dhw_temp_lo: 50, dhw_temp_hi: 50 }), none = svg({ dhw_temp_lo: null, dhw_temp_hi: null });
  probe("zero_band", zero === none && wide > none, `tank paths drawn: band 1 K ${wide}, zero-width ${zero}, no band ${none}`);
}
// Legend: every series without data, drawn with no data at all.
{
  const lg = g("Object.create(Legend.prototype)"); lg.hidden = {}; lg.host = { plan: { lowerFloorModelled: () => false, seriesUnit: () => "" } };
  const html = g("__v.html([], '')", lg), all = g("SERIES_DEFS.map((d) => d.key)");
  const shown = all.filter((k) => html.includes(`data-key="${k}"`));
  probe("nodata_chips", shown.length === all.length, `series without data: ${all.length}; greyed chips drawn: ${shown.length}; no chip: ${all.filter((k) => !shown.includes(k)).join(",")}`);
}
// Which services the slot section's buttons reach, other than Simulate, Save and Apply.
{
  const calls = [], hass = { states: {}, config: { state: "RUNNING" }, callService: (d, s) => { calls.push(s); return Promise.resolve({}); }, callWS: (m) => { calls.push(m.service || m.type); return Promise.resolve({}); } };
  const states = plan({ space: { manual_override: { active: true, expires_at: iso(Date.now() + 36e5) } } });
  const c = buildCard(Card, states, {}, hass);
  const ed = Object.values(c).find((x) => x && typeof x.clear === "function" && typeof x.deltaHtml === "function");
  calls.length = 0; ed.clear();
  probe("auto_button", !calls.includes("clear_manual_plan"), `"${L("whatif.back_to_auto")}" calls: ${calls.join(",") || "nothing"}`);
}
// The process card with a live plan sensor that publishes no description of the system yet.
{
  const P = rig.ctx.customElements.get("heatpump-optimizer-process-card"); const c = new P(); c.setConfig({ type: "custom:heatpump-optimizer-process-card" });
  const st = plan(); c.hass = { states: st, config: { state: "RUNNING" } }; if (c.connectedCallback) c.connectedCallback();
  const live = c._bodyHtml(); c.hass = { states: {}, config: { state: "RUNNING" } }; const gone = c._bodyHtml();
  probe("process_waiting", live.includes("sensor.") && gone.includes("sensor."), `sensor named when the sensor is missing: ${gone.includes("sensor.")}; when it reads but has no description: ${live.includes("sensor.")} (${live.replace(/<[^>]*>/g, " ").trim()})`);
}
// What a Home Assistant user who is not an administrator gets from the setup rows and the Health page's buttons.
{
  const run = (is_admin) => {
    const slots = [{ key: "indoor_temp_entity", entity: null, box: "house" }];
    const c = buildCard(Card, plan({ space: { setup_topology: { slots } } }), {}, { config: { state: "RUNNING" }, user: { is_admin } });
    const ed = Object.values(c).find((x) => x && typeof x.openPicker === "function");
    rig.ctx.__admin = g("isAdmin(__v)", c.hass || c._hass); const health = g("healthChecklistHtml(__v, __admin)", c.plan);
    return { picker: ed.openPicker("indoor_temp_entity") !== false, debug: g("healthDebugHtml(__v)", { hass: c.hass || c._hass, _debugAt: Date.now() }).length > 0, assign: health.includes('data-act="assign"') };
  };
  const a = run(true), u = run(false), say = (k) => `administrator ${a[k]}, other user ${u[k]}`;
  probe("row_picker", a.picker && u.picker, `a setup row opens the entity picker: ${say("picker")}`);
  probe("debug_row", a.debug && u.debug, `the Debug collection row is drawn: ${say("debug")}`);
  probe("assign_button", a.assign && u.assign, `the checklist's Assign button is drawn: ${say("assign")}`);
}
// Health: the lower floor's sentence, with heat loss learned at 1.20 and the lower floor at ratio 1.10 of it.
{
  const model = { "sensor.heat_pump_optimizer_learning_model_status": { state: "learned", last_updated: "t1", attributes: {
    heat_loss_w_per_k: 142, heat_loss: { scale: 1.2, samples: 21, learned: true }, lower_floor: { ratio: 1.1, samples: 12, learned: true } } } };
  const c = buildCard(Card, plan({ more: model }), {}, { config: { state: "RUNNING" } });
  const html = g("healthModelHtml(__v)", c.plan);
  const row = (html.split('<div class="health-row').find((r) => r.includes('data-model-row="lower"')) || "").replace(/^[^>]*>/, "").replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
  const pcts = [...row.matchAll(/(\d+) %/g)].map((m) => Number(m[1]));
  probe("health_own_figure", pcts.length > 0 && pcts.every((p) => [20, 120, 10, 110].includes(p)), row || "no lower floor row");
}
process.exit(0);
