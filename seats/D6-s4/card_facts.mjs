// Metric: number of rendered card sentences that the same rendered state contradicts, in six languages.
//  (a) block row: boost.block_sub names cooling as blocked while the space block switch publishes cooling_not_blocked
//      (switch.py TimedDutySwitch._cooling_unswitched) and the row prints boost.cooling_continues beside it;
//  (b) what-if minimum: whatif.cap_no_setpoint says the cap is "far enough below the hot water setpoint" while no
//      setpoint is published and the cap is the constant DHW_MIN_FALLBACK.
// Run: PYTHONPATH=tests/hastub node dev/audit/rounds/round13/D6/s4/card_facts.mjs [--perturb]
// Hooks: BoostStrip._rowHtml, WhatIfPanel.html (through the built card). --perturb: publish no cooling_not_blocked, and a setpoint.
import fs from "fs"; import vm from "vm"; import os from "os";
import { makeCardContext, loadCard, buildCard, planStates, collect, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb"), V = process.argv.includes("--verbose");
const { ctx } = makeCardContext(); const Card = loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
const t0 = Math.floor(Date.now()/9e5)*9e5, N = 96;
const fc = ch => Array.from({length:N},(_,i)=>({ t:new Date(t0+i*9e5).toISOString(), price:1+Math.sin(i/9)/2, [`${ch}_power`]: i%12<3?2:0,
  house_temp:21, dhw_temp:48, outdoor_temp:-2, reason: i%12<3?"cheap_price":"idle" }));
const mk = ch => ({ forecast: fc(ch), slots: [], total_energy_kwh: 10, total_cost: 12, active_now: false });
const plan = { space_plan: mk("space"), dhw_plan: mk("dhw") };
const win = { started_at:new Date(Date.now()-6e5).toISOString(), finishes_at:new Date(Date.now()+72e5).toISOString(), duration:"2" };
let block = 0, nodhw = 0, cap = 0, n = 0;
for (const lang of ["en","sv","de","fi","nb","da"]) for (const dhwBlock of [true, false]) {
  const st = planStates(plan);
  const ids = Object.keys(st); const pre = "heat_pump_optimizer";
  const sp = ids.find(i=>/space/.test(i)) || ids[1], dh = ids.find(i=>/dhw/.test(i)) || ids[2];
  const base = "heat_pump_optimizer";
  Object.assign(st[dh].attributes, { dhw_configured:true, dhw_min_temperature:40, dhw_setpoint: P?50:null, dhw_min_temperature_max: P?45:null });
  Object.assign(st[sp].attributes, { dhw_configured:true, dhw_min_temperature:40, dhw_setpoint: P?50:null, dhw_min_temperature_max: P?45:null });
  for (const [s, on] of [["block_space",1],["block_dhw",1],["boost_space",0],["dhw_boost",0]])
    st[`switch.${base}_${s}`] = { state: on?"on":"off", attributes: on ? { ...win, ...(s==="block_space"&&!P?{cooling_not_blocked:true}:{}) } : {} };
  if (!dhwBlock) delete st[`switch.${base}_block_dhw`];
  const card = buildCard(Card, st, {}, { language: lang });
  let d = collect(card.shadowRoot).join("\n"); card.dialog.open(); d += collect(card.shadowRoot).join("\n"); card.dialog.close();
  const T = (k,v) => vm.runInContext(`esc(L(${JSON.stringify(k)},${JSON.stringify(v||{})}))`, ctx), R = (k,v) => vm.runInContext(`L(${JSON.stringify(k)},${JSON.stringify(v||{})})`, ctx);
  const a = d.includes(">" + T(dhwBlock ? "boost.block_sub" : "boost.block_sub_nodhw") + "<") && d.includes(T("boost.cooling_continues")), b = d.includes(R("whatif.cap_no_setpoint",{t:vm.runInContext("fmtTemp(DHW_MIN_FALLBACK)",ctx)}));
  n += 2; if (dhwBlock) { block += a; cap += b; } else nodhw += a;
  if (V) console.log(lang, sp, "block_sub", d.includes(T("boost.block_sub")), "cont", d.includes(T("boost.cooling_continues")), "cap", b, "range", /wi-dhw-min/.test(d));
}
console.log(`RESULT rendered_cases=${n} count`); console.log(`RESULT block_contradicted=${block} count\nRESULT block_nodhw_contradicted=${nodhw} count\nRESULT refuted=${block+nodhw+cap} count`); console.log(`RESULT cap_without_setpoint=${cap} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`); console.log("RESULT thread_factor=1.0 ratio"); console.log("RESULT swapins=0 count");
