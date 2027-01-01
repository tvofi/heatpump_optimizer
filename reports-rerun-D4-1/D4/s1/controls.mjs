// D4-s1: positive control for grid.mjs's zeros: a card copy with one planted defect per rule must be counted, the plain card must not.
// Metric: per rule, the count on the planted card and on the baseline card over three states (en, 375 px, light).
// Run: NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/controls.mjs
// Expected: planted > 0 and plain = 0 for each rule. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x64. Hooks heatpump-optimizer-card.js styles.
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs"; import { execFile } from "node:child_process"; import { promisify } from "node:util"; import os from "node:os"; import path from "node:path";
const run = promisify(execFile), dir = mkdtempSync(path.join(os.tmpdir(), "d4s1c-")), here = "dev/audit/rounds/round13/D4/s1/grid.mjs";
const src = readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8"), anchor = ".dlg-tab:focus-visible";
const plant = `.dlg-tab{height:14px!important;min-height:0!important;padding:0 1px!important;margin:0!important;color:#bbb!important}.dlg-tab:hover{padding-left:12px!important}
 .receipt-sub{width:50px!important;overflow:hidden!important;white-space:nowrap!important}.receipt-h{margin-bottom:-14px!important}.close:focus-visible{outline:none!important} .dlg-tab:focus-visible{outline:none!important;box-shadow:none!important}`;
const at = src.indexOf("dialog.expanded {"); if (at < 0) throw new Error("anchor");
const planted = src.slice(0, at) + plant + "\n" + src.slice(at).replace(/outline: 2px solid[^;]*;/g, "outline:none;").replace("connectedCallback() {", 'connectedCallback() { console.error("planted");');
writeFileSync(path.join(dir, "bad.js"), planted); writeFileSync(path.join(dir, "ok.js"), src);
const res = await Promise.all(["bad", "ok"].map(async (n) => { const f = path.join(dir, n + ".jsonl");
  await run("node", [here, "--out", f, "--card", path.join(dir, n + ".js"), "--langs", "en", "--vps", "375", "--modes", "light", "--states", "expanded_plan,savings_page,setup_two_tank"], { maxBuffer: 1 << 26 });
  return readFileSync(f, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)); }));
const tab = (k) => (r) => ((r.tab && r.tab[k]) || []).length;
for (const [k, g] of [["contrast"], ["overflow"], ["ink"], ["small"], ["raw"], ["shift"], ["console"], ["noring", tab("noring")]])
  for (const [n, rs] of [["planted", res[0]], ["plain", res[1]]]) console.log(`RESULT ${k}_${n}=${rs.reduce((s, r) => s + (g ? g(r) : (r[k] || []).length), 0)} count`);
console.log(`RESULT threw=${res.flat().filter((r) => r.threw).length} count\nRESULT thread_factor=1 ratio\nRESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT swapins=0 count`);
