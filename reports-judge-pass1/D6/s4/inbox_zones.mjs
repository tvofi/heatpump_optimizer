// Metric: refuted = languages in which the advisor says "the plan is already as cheap as your settings allow" for a plan the user
//   pinned to the dearest hours (the same kWh in the cheapest hours costs less); zone_wrong = zone sentences that misstate their row.
// Run: PYTHONPATH=tests/hastub node dev/audit/rounds/round13/D6/s4/inbox_zones.mjs [--perturb]   Expected refuted 6, zone_wrong 0 of 42; perturbed refuted 0.
// Hooks: card advisorInboxHtml(), zoneFacts(), healthZoneRow(). --perturb: the gap advisor publishes advice, so the sentence is not shown.
import fs from "fs"; import vm from "vm"; import os from "os";
import { makeCardContext, loadCard, buildCard, planStates, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb");
const { ctx } = makeCardContext(); const Card = loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
const t0 = Math.floor(Date.now()/9e5)*9e5, N = 48, price = i => i < 8 ? 3 : 1, on = i => i < 8 ? 2 : 0;
const fc = ch => Array.from({length:N},(_,i)=>({ t:new Date(t0+i*9e5).toISOString(), price:price(i), [`${ch}_power`]: ch==="space"?on(i):0, house_temp:21, dhw_temp:48, reason: on(i)?"manual_plan":"idle" }));
const cost = [...Array(N).keys()].reduce((a,i)=>a+on(i)*price(i)/4,0), cheapest = 8*2*1/4;
const mk = ch => ({ forecast: fc(ch), slots: [], total_energy_kwh: 4, total_cost: ch==="space"?cost:0, active_now: false });
const suffix = vm.runInContext("JSON.stringify(ADVISOR_SUFFIXES.gap)", ctx);
let refuted = 0, wrong = 0, zones = 0;
for (const lang of ["en","sv","de","fi","nb","da"]) {
  const st = planStates({ space_plan: mk("space"), dhw_plan: mk("dhw") });
  if (P) for (const s of [].concat(JSON.parse(suffix))) st[`sensor.heat_pump_optimizer${s}`] = { state: "25", attributes: { top_slot: "indoor_temp_entity", gaps: [{ key: "indoor_temp_entity", label: "Indoor" }] } };
  const card = buildCard(Card, st, {}, { language: lang }); ctx.__c = card;
  const E = s => vm.runInContext(s, ctx);
  refuted += E("advisorInboxHtml(__c)").includes(E('esc(L("advisor.inbox_empty"))')) && cost > cheapest;
  const row = { temperature: 20.4, target_c: 21, min_c: 19, heated: false, measured: false, call_share: 0.37 };
  const facts = E(`zoneFacts(${JSON.stringify(row)}).join("|")`), meas = E(`zoneFacts(${JSON.stringify({ ...row, measured: true })}).join("|")`);
  const hz = E(`healthZoneRow({row:${JSON.stringify(row)},place:"upper_zone",label:"Up",id:"a"},null,null,[])`);
  for (const ok of [facts.includes(E('L("setup.zone_held",{target:"21.0",min:"19.0"})')), facts.includes(E('L("setup.zone_unheated")')), facts.includes(E('L("setup.zone_modelled",{t:"20.4"})')),
    meas.includes(E('L("setup.zone_measured",{t:"20.4"})')), hz.includes(E('esc(L("health.zone_modelled"))')), hz.includes(E('esc(L("health.zone_calls",{v:37}))')), E('L("health.metric_zone")').length > 0 && hz.includes("37")]) { zones++; wrong += !ok; }
}
console.log(`plan cost ${cost}, same energy in the cheapest hours ${cheapest}`);
console.log(`RESULT refuted=${refuted} count\nRESULT zone_sentences=${zones} count\nRESULT zone_wrong=${wrong} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
