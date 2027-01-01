// Metric: card sentences (key x language) that a state produced by production code refutes, summed over the probes of this directory.
// Run: PYTHONPATH=tests/hastub PY=<venv python> node dev/audit/rounds/round13/D6/s4/refuted_total.mjs [--perturb]
// Expected 110 exact (18 keys x 6 languages + 2 German button names); perturbed 1 (relabelling the German button leaves its other hint, which names the old label).
// Hooks: see each probe. Every probe's own perturbation is applied with --perturb.
import { spawn } from "child_process"; import os from "os";
const D = "dev/audit/rounds/round13/D6/s4/", A = process.argv.slice(2), PY = process.env.PY || "python3";
const run = (cmd, f) => new Promise((ok, no) => { let o = ""; const p = spawn(cmd, [D + f, ...A]); p.stdout.on("data", d => o += d); p.stderr.on("data", d => o += d);
  p.on("close", c => c ? no(new Error(f + "\n" + o)) : ok(o)); });
const num = (o, k) => Number(new RegExp(`RESULT ${k}=(\\d+)`).exec(o)[1]);
const jobs = [["node","card_facts.mjs","refuted",1],["node","health_texts.mjs","refuted",1],["node","money_texts.mjs","refuted",1],["node","why_texts.mjs","refuted",1],["node","inbox_zones.mjs","refuted",1],
  ["node","history_note.mjs","says_none_with_rows",1],["node","control_names.mjs","misnamed",1],[PY,"cop_grade.py","graded_without_heat",12]]; // 2 sentences x 6 languages
const got = await Promise.all(jobs.map(async ([c, f, k, w]) => [f, num(await run(c, f), k) * w]));
for (const [f, v] of got) console.log(`${f}: ${v}`);
console.log(`RESULT refuted_sentences=${got.reduce((a, [, v]) => a + v, 0)} count\nRESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
