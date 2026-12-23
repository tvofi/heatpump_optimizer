// Card half of en6.py (run by it, not alone): renders each job through the real card
// (tests/card_rig.mjs, baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce) and prints what it shows as JSON.
// From the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en6.py
// Expected output counts: see en6.py. Linux x86_64, 4 cores.
import fs from "fs";
import vm from "vm";
import { makeCardContext, loadCard, buildCard, planStates, historyApi, withActuals, flushHistory,
  frozenDateClass, collect, CARD_PATH, EDITOR_TAG, HISTORY_IDS, DEFAULT_SPACE, DEFAULT_DHW, HOUR }
  from "../../../../../../../tests/card_rig.mjs";

const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const src = fs.readFileSync(CARD_PATH, "utf8");
const P = "sensor.heat_pump_optimizer_";
const RealDate = Date;

async function run(job) {
  const rig = makeCardContext();
  const Card = loadCard(rig.ctx, src);
  const fn = (n) => vm.runInContext(n, rig.ctx);
  const L = fn("L");
  rig.ctx.Date = frozenDateClass(RealDate, job.now);
  const iso = (t) => new RealDate(t).toISOString();
  // A 24 h quarter-hour plan from `now`; `run` = [first, last) steps that heat the house.
  const [a, b] = job.run || [0, 0];
  const fc = Array.from({ length: 96 }, (_, i) => ({ t: iso(job.now + i * 900000), price: 1.0,
    price_known: true, space_power: i >= a && i < b ? 2 : 0, room: 21, outdoor: 0 }));
  const base = planStates({
    space_plan: { forecast: fc, slots: [], total_energy_kwh: 0, total_cost: 0, active_now: false },
    dhw_plan: { forecast: fc.map((p) => ({ t: p.t, price: 1.0, dhw_power: 0 })), slots: [],
      total_energy_kwh: 0, total_cost: 0, active_now: false } });
  const states = { ...base };
  for (const [id, st] of Object.entries(job.states || {})) {
    const full = id === "space" ? DEFAULT_SPACE : id === "dhw" ? DEFAULT_DHW : id.includes(".") ? id : P + id;
    states[full] = { state: st.state ?? states[full]?.state,
      attributes: { ...(states[full]?.attributes || {}), ...(st.attributes || {}) } };
  }
  const text = (h) => String(h).replace(/<[^>]*title="([^"]*)"[^>]*>/g, " $1 ").replace(/<[^>]+>/g, " ")
    .replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, " ").trim();
  if (job.kind === "helper") {
    const Editor = rig.ctx.customElements.get(EDITOR_TAG);
    const ed = new Editor();
    ed.setConfig({});
    ed.hass = { states, language: "en" };
    return { shown: ed._form.computeHelper({ name: job.name }) };
  }
  if (job.kind === "history") {
    const api = historyApi({ [HISTORY_IDS.action]: job.log.map((r) => ({ t: job.now - r.ago * HOUR,
      state: r.state, attributes: r.attributes })) });
    const all = withActuals(states);
    const card = buildCard(Card, all, {}, { callApi: api.callApi });
    card.view.panBy(-10 * HOUR);
    await flushHistory();
    card.dialog.open();
    await flushHistory();
    card._render();
    return { bands: (collect(card.shadowRoot).join("\n").match(/class="actioned-band"/g) || []).length };
  }
  const card = buildCard(Card, states, {});
  const plan = card.plan;
  if (job.kind === "headline") {
    const html = fn("headlineHtml")(plan, card._config, { score: true });
    return { shown: text(html), title: L("headline.score_title") };
  }
  if (job.kind === "score") {
    return { shown: fn("scoreParts")(plan).map((p) => fn("scoreRowTitle")(p)),
      drivers: Object.fromEntries(fn("scoreParts")(plan).map((p) => [p.key, p.drivers])),
      reasons: Object.fromEntries(fn("scoreParts")(plan).map((p) => [p.key, p.reason])) };
  }
  if (job.kind === "narrative") {
    const n = plan.statEntity("_plan_narrative");
    return { shown: fn("narrativeParts")(plan, n, n.attributes.lines).summary };
  }
  if (job.kind === "tiles") {
    return { shown: text(fn("tilesHtml")(plan, card._config, null, job.now)) };
  }
  if (job.kind === "pill") {
    const pill = fn("statusPill")(plan, job.now);
    return { key: pill && pill.key, shown: pill ? `${pill.text} | ${pill.title}` : "" };
  }
  if (job.kind === "lane") {
    card.dialog.open();
    const svgs = fn("chartSvgs")(card.shadowRoot);
    const svg = svgs[svgs.length - 1];
    const lane = [...svg.querySelectorAll(".lane")].find((e) => e.dataset.channel === "space");
    svg._listeners.keydown.forEach((f) => f({ key: "Enter", target: lane, preventDefault() {}, stopPropagation() {} }));
    return { shown: lane.getAttribute("aria-label"), menu: text(card.lanes.menu ? card.lanes.menu.innerHTML : "") };
  }
  throw new Error(job.kind);
}

const out = {};
for (const [k, job] of Object.entries(jobs)) out[k] = await run(job);
process.stdout.write("\n" + JSON.stringify(out));
process.exit(0);
