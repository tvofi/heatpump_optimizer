// verify-D6-2, D6-s4-01 (own harness). Metric: per text key, the production states of a grid for which the card prints it while the state contradicts it; English and German text shown.
// Run from the tree root: PYTHONPATH=tests/hastub PY=<venv python> node $HOME/verify-D6-2/v_s4_card.mjs   Expected: REPORT.md (exact).
import fs from "fs"; import vm from "vm"; import os from "os"; import path from "path"; import { execFileSync } from "child_process"; import { pathToFileURL, fileURLToPath } from "url";
const { makeCardContext, loadCard, CARD_PATH } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")));
const o = execFileSync(process.env.PY, [path.join(path.dirname(fileURLToPath(import.meta.url)), "v_s4_states.py")], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }), c = JSON.parse(o.slice(o.indexOf('{"energy"')));
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH, "utf8")); const run = s => vm.runInContext(s, ctx), L = k => run(`L(${JSON.stringify(k)})`);
run('setLanguage("en")'); const say = (k, bad, n, x) => console.log(`${bad ? "FALSE" : "true "} ${k}: ${bad} of ${n} states | ${L(k).slice(0, 170)} | ${x}`);
const e = c.energy.filter(r => r[3].includes("run")); say("whynow.explain_energy", e.length, c.energy.length, "run at positive price for [price,pv,export]: " + JSON.stringify(e.map(r => r.slice(0, 3))));
const cr = x => run(`copReading({cop_observability:"heat_metered",watched_buckets:0,scale:1,cop_refusal:${JSON.stringify(x)}})`).reason;
const j = Object.entries(c.jump).filter(([k, v]) => Number(k) > 0 && v && cr(v) === L("health.cop_reason_counter_rollover")); say("health.cop_reason_counter_rollover", j.length, 3, JSON.stringify(c.jump));
const a = Object.entries(c.ask).filter(([k, v]) => k.startsWith("drawn 2") && v && cr(v) === L("health.cop_reason_draw_off_ask")); say("health.cop_reason_draw_off_ask", a.length, 3, JSON.stringify(c.ask));
const f = Object.entries(c.frozen).map(([k, v]) => [k, run(`learnerPhase(${JSON.stringify(v)})`).text]); say("health.learner_frozen_other", f.filter(([k, t]) => k === "ventilation" && t === L("health.learner_frozen_other")).length, 3, JSON.stringify(f));
const g = Object.entries(c.cop).filter(([, v]) => !v[0] && v[1] !== null); say("score.part_machine", g.length, 3, JSON.stringify(c.cop)); say("score.reason_cop_unmeasurable", g.length, 3, "same states");
const m = Object.entries(c.months).filter(([, r]) => r.saving_wood_cost === "not_counted" && r.savings_sek === null); say("savings.wood_note", m.length, 3, JSON.stringify(c.months));
const p = c.months.priced; say("receipt.covers", p.savings_sek !== null && Math.abs(p.savings_sek - (p.baseline_sek - p.actual_sek)) > 0.005 ? 1 : 0, 1, "saving against spot difference " + p.savings_sek + " / " + (p.baseline_sek - p.actual_sek));
for (const k of ["boost.block_sub", "boost.cooling_continues", "whatif.cap_no_setpoint", "plan.history_unavailable", "replay.no_meter", "setup.assistant_disclaimer", "advisor.inbox_empty", "health.cop_reason_heat_metered"]) console.log("text", k, "|", L(k));
run('setLanguage("de")'); for (const k of ["setup.assistant_btn_apply", "setup.assistant_result", "setup.assistant_result_refused", "setup.assistant_stage_hint"]) console.log("de", k, "|", L(k));
const ub = run('Object.entries(STRINGS.de).filter(([k,v])=>/Übernehmen/.test(typeof v==="string"?v:JSON.stringify(v))).map(([k])=>k).join(",")'); console.log("de keys naming Übernehmen:", ub, `\nRESULT load1=${os.loadavg()[0].toFixed(2)}`);
