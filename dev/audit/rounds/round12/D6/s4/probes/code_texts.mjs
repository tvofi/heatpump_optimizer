// D6-s4 probe: the prose literals of the card outside its string tables, executed.
// Metric: count of those literals whose stated fact the executed card or backend contradicts. Key: the text the card returns or logs.
// Command (export root): PY=$HOME/venv-ci/bin/python3 PYTHONPATH=tests/hastub node dev/audit/rounds/round12/D6/s4/probes/code_texts.mjs
// Expected: RESULT code_text_false=0 count, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";
const { makeCardContext, CARD_TAG } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const C = "custom_components/heatpump_optimizer/";
const src = fs.readFileSync(C + "www/heatpump-optimizer-card.js", "utf8");
let bad = 0;
const row = (name, wrong, facts) => { bad += wrong ? 1 : 0; console.log(`PROBE ${name} arm=false misleads=${wrong ? 1 : 0} ${facts}`); };

// 1-2: the overlap refusal against the backend's own, over every pair of a small spec set.
const { ctx } = makeCardContext();
vm.runInContext(src + "\n;globalThis.__q = quietOverlapProblem;", ctx);
const specs = ["", "06:00-08:00", "22:00-06:00", "Mo-Fr 07:00-09:00", "Sa 00:00-12:00", "Su 23:00-02:00"];
const cases = [];
for (const s of specs) for (const o of specs) for (const d of specs) cases.push([s, o, d]);
const backend = JSON.parse(execFileSync(process.env.PY || "python3", ["-c",
  "import sys,json\nfrom custom_components.heatpump_optimizer.quiet_windows import overlap_problem as f\n" +
  "print(json.dumps([(lambda r: str(r) if r is not None else None)(f(*c)) for c in json.load(sys.stdin)]))"],
  { input: JSON.stringify(cases), env: { ...process.env, PYTHONPATH: `tests/hastub${path.delimiter}.` } }).toString().trim().split("\n").pop());
let differ = 0, refused = 0;
cases.forEach((c, i) => {
  const card = ctx.__q(...c);
  if (card) refused += 1;
  // Which half of a night-wrapping window is named may differ; the refusal, its kind and its day may not.
  const gist = (t) => t && t.replace(/\d\d:\d\d-\d\d:\d\d/g, "");
  if ((gist(card) || null) !== (gist(backend[i]) || null)) { differ += 1; if (differ < 4) console.log("  differs", JSON.stringify(c), card, "|", backend[i]); }
});
row("code:overlap_text", differ > 0, `cases=${cases.length} refused=${refused} differ=${differ}`);

// 3-5: a second, different copy of the card: the first stays, and the console says so.
const second = makeCardContext();
const logged = [];
second.ctx.console = { ...console, error: (t) => logged.push(t), info() {}, warn() {} };
const Old = class {}; Old.cardVersion = "1.0.0";
second.ctx.customElements.define(CARD_TAG, Old);
vm.runInContext(src, second.ctx);
const kept = second.ctx.customElements.get(CARD_TAG) === Old;
const url = /URL_BASE = "([^"]+)"/.exec(fs.readFileSync(C + "frontend.py", "utf8"))[1];
row("code:duplicate_card", !(kept && logged.length === 1 && logged[0].includes("v1.0.0 is already registered and stays in use") && logged[0].includes(`${url}/`)),
  `kept_first=${kept} logged=${logged.length} static_url=${url}`);

// 6: the picker entry: price, power and temperature series on one axis, each with a toggle.
const entry = ctx.window.customCards[0];
const defs = vm.runInContext("SERIES_DEFS.map((d) => d.key)", ctx);
const has = ["price", "space_slots", "dhw_slots", "house_temp", "dhw_temp"].every((k) => defs.includes(k));
const chips = (src.match(/data-key="\$\{/g) || []).length;
row("code:picker_description", !(has && chips > 0 && /per-series toggles/.test(entry.description)), `series=${defs.length} toggle_templates=${chips}`);
console.log(`RESULT code_text_false=${bad} count`);
