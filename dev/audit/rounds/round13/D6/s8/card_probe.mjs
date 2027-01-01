// Scratch probes of the shipped card through tests/card_rig.mjs. Run: node dev/audit/rounds/round13/D6/s8/card_probe.mjs
import fs from "node:fs"; import vm from "node:vm";
import { makeCardContext, loadCard, buildCard, collect, planStates } from "../../../../../../tests/card_rig.mjs";
const src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const rig = makeCardContext(); const Card = loadCard(rig.ctx, src); const g = (e) => vm.runInContext(e, rig.ctx);
console.log("fn", g("typeof statusPill + typeof idleWhyHtml + typeof BoostStrip"));
const t0 = Date.now() - Date.now() % 9e5;
const mk = (p) => Array.from({length: 8}, (_, i) => ({t: new Date(t0 + i*9e5).toISOString(), price: 2 - i/10, space_power: i===2?p:0, dhw_power: 0, dhw_temp: 50}));
for (const p of [0, 0.04, 0.08, 0.2]) {
  rig.ctx.__fc = mk(p); rig.ctx.__row = [{field: "space_power", value: p, t: t0 + 2*9e5, reason: null}];
  console.log("idleWhy", p, g("idleWhyHtml(__row, {space: __fc, dhw: [], dhwMin: 45, priceUnit: 'SEK'})").length);
}
for (const f of ["startupPhase","optimizerMode","inputAssigned","planState","boostSwitch","hasNoState"]) console.log(g(f + ".toString()"));
console.log(g("[...IDLE_FAMILY].join()"), g("JSON.stringify(SERIES_DEFS.find(d=>d.band))"));
const strip = g("Object.create(BoostStrip.prototype)"); strip.pending = {space: {minutes: 120}}; rig.ctx.__s = strip;
console.log(g("__s._rowHtml(BOOST_ROWS[0].channel==='space'?BOOST_ROWS[0]:BOOST_ROWS[1], {state:'off',attributes:{}}, null, 'starting', Date.now(), false, '')"));
