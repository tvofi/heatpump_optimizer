// METRIC (D13.M3): `blocked` verdicts on merged pull requests of v11.0.0..baseline, by class word, then by bucket.
//   Key: the first line of each comment/review body as statsHistogram parses it (VERDICT_RE of web-fix-wave.js);
//   merged = first-parent commit whose number fetchPullsBySha/enumerateMerges resolves.
// BUCKETING (this seat's judgement; a word in no row is `unbucketed` and printed):
//   engineering      what is wrong is the change, its tests or its harness
//   record-and-body  what is wrong is a body, a figure, a carry, a root-cause answer, an approval
//   orchestration    CI state, merge state, head state, a regenerated table, a stopped seat
//   A word VERDICT_CLASSES does not teach keeps its own row, marked UNTAUGHT, and is bucketed by its reason line.
// Command (repo root): node dev/audit/rounds/round13/D13/s2/block_classes.mjs <snapshot.jsonl> [since=v11.0.0]
//   (snapshot: fetch_window.mjs beside this file). Hooks tools/policy/policy_lint.mjs:statsHistogram.
// EXPECTED, exact (default window; `unbucketed` is 0 there, 37 since v10.0.0): blocked=30 engineering=21 record_and_body=0 orchestration=9 untaught=6 merges=197 api_failures=0.
// PERTURBATION (built in, in memory): one blocked first line re-shaped out of the grammar -> blocked 30 to 29, outside +1.
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B8, 4 cores.
import { loadLint, snapshot, population, tail } from './lib.mjs'
const [file, since] = process.argv.slice(2)
const BUCKET = {
  engineering: ['mutation-vacuous', 'harness', 'null-control', 'class-open', 'product-tradeoff-regression', 'metric-gamed', 'architecture-unsound', 'code-defect', 'introduced-red', 'class-ratchet-red',
    'double-fix', 'correctness', 'test-failure', 'logic-bug', 'fail-open', 'regression'],
  record_and_body: ['claims', 'version', 'carry-missing', 'carry', 'root-cause-unanswered', 'root-cause-detectable', 'root-cause-unrecorded', 'red-unanswered', 'body', 'contract', 'ungated', 'preflight-mismatch'],
  orchestration: ['head-moved', 'conflict', 'ci-red', 'ci-wait', 'ci-pending', 'ci-cancelled', 'absorb-verify', 'seat-refused'],
}
const bucketOf = (w) => Object.keys(BUCKET).find((b) => BUCKET[b].includes(w)) ?? 'unbucketed'
const L = await loadLint()
const taught = L.blockClasses()
const P = population(L, snapshot(file, since))
const measure = (fetched) => {
  const h = L.statsHistogram(P.prs, fetched, L.verdictClasses())
  const rows = [...h.verdicts].filter(([w]) => w !== L.passingVerdict()).map(([w, c]) => ({ w, n: c.entries, prs: [...c.prs], b: bucketOf(w), taught: taught.includes(w) }))
  const sum = (f) => rows.filter(f).reduce((a, r) => a + r.n, 0)
  return { h, rows, blocked: sum(() => true), by: (b) => sum((r) => r.b === b), untaught: sum((r) => !r.taught) }
}
const m = measure(P.fetched)
for (const r of m.rows.sort((a, b) => b.n - a.n)) console.log(`ROW ${r.w}${r.taught ? '' : ' UNTAUGHT'}  verdicts=${r.n} prs=${r.prs.length} (${r.prs.map((p) => '#' + p).join(' ')}) bucket=${r.b}`)
for (const u of m.h.unclassified) console.log(`OUTSIDE-GRAMMAR ${u}`)
for (const w of taught.filter((t) => !m.rows.some((r) => r.w === t))) console.log(`TAUGHT-UNUSED ${w} bucket=${bucketOf(w)}`)
console.log(`RESULT merges=${P.prs.length} merges`)
console.log(`RESULT api_failures=${P.api_failures} reads`)
console.log(`RESULT blocked=${m.blocked} verdicts`)
for (const b of [...Object.keys(BUCKET), 'unbucketed']) console.log(`RESULT ${b}=${m.by(b)} verdicts`)
console.log(`RESULT untaught=${m.untaught} verdicts`)
console.log(`RESULT outside_grammar=${m.h.unclassified.length} lines`)
for (const [o, c] of m.h.endpoints) console.log(`RESULT endpoint_${o.replace(' ', '_')}=${c.entries} verdicts`)
const copy = new Map([...P.fetched].map(([k, v]) => [k, { ...v, comments: v.comments.map((c) => ({ ...c })) }]))
outer: for (const f of copy.values()) for (const c of f.comments) if (/^Fix review: blocked /.test(c.body)) { c.body = c.body.replace('Fix review: blocked ', 'Fix review: PASS — blocked '); break outer }
const q = measure(copy)
console.log(`RESULT perturbed_blocked=${q.blocked} verdicts`)
console.log(`RESULT perturbed_outside_grammar=${q.h.unclassified.length} lines`)
tail()
