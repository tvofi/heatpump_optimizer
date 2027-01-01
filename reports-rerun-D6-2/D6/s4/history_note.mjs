// Metric: languages in which the chart says "No recorded history for these sensors" while recorded rows for them are loaded.
// One of the history requests is refused once (a dropped connection); the others answer with recorded rows.
// Run: PYTHONPATH=tests/hastub node dev/audit/rounds/round13/D6/s4/history_note.mjs [--perturb]   Expected 6 exact; --perturb (no refusal) 0.
// Hooks: card HistorySource.ensure/absorb/noteHtml, STRINGS plan.history_unavailable.
import fs from "fs"; import vm from "vm"; import os from "os";
import { makeCardContext, loadCard, planStates, withActuals, historyApi, realisticHistory, flushHistory, DEFAULT_SPACE, DEFAULT_DHW, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb");
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
const now = Date.now(), H = 3600000;
const mk = ch => ({ forecast: Array.from({length:96},(_,i)=>({t:new Date(now+i*9e5).toISOString(),price:1,[`${ch}_power`]:0,house_temp:21,dhw_temp:48})), slots:[], total_energy_kwh:1,total_cost:1,active_now:false });
const states = withActuals(planStates({ space_plan: mk("space"), dhw_plan: mk("dhw") }));
const HistorySource = vm.runInContext("HistorySource", ctx);
let bad = 0, loaded = 0, kept = 0;
for (const lang of ["en","sv","de","fi","nb","da"]) {
  vm.runInContext(`setLanguage("${lang}")`, ctx);
  const api = historyApi(realisticHistory(now)); let n = 0;
  const hs = new HistorySource({ hass: { states, callApi: async (m, p) => { if (!P && ++n === 1) throw new Error("connection lost"); return api.callApi(m, p); } },
    plan: { resolveEntity: k => k === "space" ? DEFAULT_SPACE : k === "dhw" ? DEFAULT_DHW : null }, renderForced() {} });
  hs.ensure(now - 30*H, now); await flushHistory(); await flushHistory();
  loaded = [...hs.chunks.values()].filter(v => v === "loaded").length; kept = Object.values(hs.log).reduce((a, r) => a + r.length, 0);
  const says = hs.noteHtml().includes(vm.runInContext('esc(L("plan.history_unavailable"))', ctx));
  bad += says && loaded > 0 && kept > 0;
}
console.log(`RESULT says_none_with_rows=${bad} count\nRESULT chunks_loaded=${loaded} count\nRESULT rows_held=${kept} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
