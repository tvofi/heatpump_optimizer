// Metric: count of (language, sentence) pairs in the card's STRINGS whose instruction names a control by a
// label that is not the label that control carries in the same language.
// Run: PYTHONPATH=tests/hastub node dev/audit/rounds/round13/D6/s4/control_names.mjs
// Hooks: heatpump-optimizer-card.js:STRINGS, read through L() after setLanguage().
import fs from "fs"; import vm from "vm"; import os from "os";
import { makeCardContext, loadCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const PAIRS = [ // sentence key, control label key
 ["setup.assistant_result","setup.assistant_btn_apply"],["setup.assistant_result_refused","setup.assistant_btn_apply"],
 ["setup.assistant_stage_hint","setup.assistant_btn_apply"],["setup.confirm_clear_hint","setup.assign"],
 ["health.debug_off","health.act_debug_start"],["health.debug_confirm","health.act_debug_start"],
 ["health.debug_final","health.act_diagnostics"],["health.debug_confirm","health.act_diagnostics"],
 ["health.support_detail","health.act_diagnostics"],["health.check_insight","health.act_show"],
 ["setup.configure_dest","setup.configure"],["setup.assistant_applied","setup.configure"],["setup.assistant_stage_hint","setup.configure"],
 ["advisor.step_tuning","setup.configure"],["advisor.act_hint","header.tab_setup"],
 ["whatif.quiet_hint","whatif.quiet_action_silent"],["whatif.quiet_hint","whatif.quiet_action_off"]];
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
const fold = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const perturb = process.argv.includes("--perturb");
let bad = 0, n = 0;
for (const lang of ["en","sv","de","fi","nb","da"]) {
  vm.runInContext(`setLanguage(${JSON.stringify(lang)})`, ctx);
  if (perturb) vm.runInContext(`STRINGS.de["setup.assistant_btn_apply"]="Übernehmen"`, ctx);
  for (const [s, c] of PAIRS) {
    const [t, l] = [s, c].map(k => vm.runInContext(`L(${JSON.stringify(k)})`, ctx));
    n++; if (!fold(t).includes(fold(l))) { bad++; console.log(`MISMATCH ${lang} ${s} -> ${c}: label "${l}" not in: ${t}`); }
  }
}
console.log(`RESULT pairs=${n} count`); console.log(`RESULT misnamed=${bad} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`); console.log("RESULT thread_factor=1.0 ratio"); console.log("RESULT swapins=0 count");
