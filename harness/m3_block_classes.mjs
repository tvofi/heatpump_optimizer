#!/usr/bin/env node
// R12 D13 s2 M3 -- block classes, three ways.
// Run (from repo root): node dev/audit/rounds/round12/D13/s2/m3_block_classes.mjs <window.json> [--drop-taught <class>] [--reshape <pr>]
// Population: every verdict (issue comment or PR review, first line after trim matching
//   ^Fix review:\s*(merge|blocked)) on the window's merged PRs, ordered by time.
// Grammar: web-fix-wave.js VERDICT_RE and VERDICT_CLASSES, read from the tree via
//   policy_lint.mjs waveVerdictRe()/blockClasses() (instrumented symbols).
// Count key: the class word the wave grammar captures (m[5]); a bare blocked is `(bare)`;
//   a word not in VERDICT_CLASSES is its own row `untaught:<word>`; a verdict line
//   outside VERDICT_RE is its own row `outside-grammar`.
// BUCKETING (this seat's, stated here):
//   engineering   = mutation-vacuous harness null-control class-open product-tradeoff-regression
//                   metric-gamed architecture-unsound ci-red
//   record-body   = claims version carry-missing carry root-cause-unanswered root-cause-detectable
//                   root-cause-unrecorded body contract absorb-verify preflight-mismatch red-unanswered
//   orchestration = head-moved conflict ci-wait ci-pending ci-cancelled ungated
//   unrouted      = other, (bare), untaught:*, outside-grammar
// --wave <file> reads VERDICT_RE/VERDICT_CLASSES from a copy of web-fix-wave.js (the fix's perturbation:
//   teach a word in the copy and its untaught row moves into a taught row).
// Perturbations: --drop-taught <c> removes c from the taught list (its blocks move to untaught:<c>);
//   --reshape <pr> rewrites that PR's first verdict out of the grammar (moves one verdict to outside-grammar).
import fs from 'node:fs'
import { waveVerdictRe, blockClasses } from '../../../../../../tools/policy/policy_lint.mjs'
const args = process.argv.slice(2)
const W = JSON.parse(fs.readFileSync(args[0], 'utf8'))
const opt = (k) => { const i = args.indexOf(k); return i < 0 ? null : args[i + 1] }
const waveText = opt('--wave') ? fs.readFileSync(opt('--wave'), 'utf8') : undefined
let taught = blockClasses(waveText)
if (opt('--drop-taught')) taught = taught.filter((c) => c !== opt('--drop-taught'))
const re = waveVerdictRe(waveText)
const B = {
  engineering: 'mutation-vacuous harness null-control class-open product-tradeoff-regression metric-gamed architecture-unsound ci-red',
  'record-body': 'claims version carry-missing carry root-cause-unanswered root-cause-detectable root-cause-unrecorded body contract absorb-verify preflight-mismatch red-unanswered',
  orchestration: 'head-moved conflict ci-wait ci-pending ci-cancelled ungated',
}
const bucketOf = (k) => { for (const [b, s] of Object.entries(B)) if (s.split(' ').includes(k)) return b; return 'unrouted' }
const unbucketed = taught.filter((c) => c !== 'other' && bucketOf(c) === 'unrouted')
const rows = new Map(); const buckets = new Map(); const ex = new Map(); const prsPer = new Map()
let offPrefix = 0
let verdicts = 0, blocked = 0, merges = 0, outside = 0
const reshape = opt('--reshape')
for (const [n, p] of Object.entries(W.prs)) {
  if (!p) continue
  const walk = [...p.comments.map((c) => ({ ...c, at: c.created_at, origin: 'issue comment' })), ...p.reviews.map((c) => ({ ...c, at: c.submitted_at, origin: 'review' }))]
    .sort((a, b) => String(a.at ?? '').localeCompare(String(b.at ?? '')))
  let first = true
  for (const c of walk) {
    let line = String(c.body ?? '').trim().split('\n')[0]
    if (/^Fix review:/i.test(line) && !/^Fix review:\s*(merge|blocked)/i.test(line)) offPrefix++
    if (!/^Fix review:\s*(merge|blocked)/i.test(line)) continue
    if (reshape === n && first) { line = line.replace(/^Fix review:\s*/, 'Fix review: BLOCKED — '); first = false }
    verdicts++
    const m = re.exec(line)
    let key
    if (!m) { key = 'outside-grammar'; outside++ }
    else if (m[1]) { merges++; continue }
    else key = !m[5] ? '(bare)' : taught.includes(m[5]) ? m[5] : `untaught:${m[5]}`
    if (key !== 'outside-grammar') blocked++
    rows.set(key, (rows.get(key) ?? 0) + 1)
    if (!prsPer.has(key)) prsPer.set(key, new Set()); prsPer.get(key).add(n)
    if (!ex.has(key)) ex.set(key, `#${n} ${c.origin} ${c.id}: ${line.slice(0, 110)}`)
    const b = key === 'outside-grammar' || key === '(bare)' || key.startsWith('untaught:') || key === 'other' ? 'unrouted' : bucketOf(key)
    buckets.set(b, (buckets.get(b) ?? 0) + 1)
  }
}
console.log(`RESULT prs=${Object.keys(W.prs).length} verdicts=${verdicts} merge=${merges} blocked=${blocked} outside_grammar=${outside} taught_classes=${taught.length} unbucketed_taught=${unbucketed.join(',') || 'none'}`)
for (const [k, v] of [...rows].sort((a, b) => b[1] - a[1])) console.log(`ROW ${k.padEnd(34)} ${String(v).padStart(4)} prs=${prsPer.get(k).size}  e.g. ${ex.get(k)}`)
for (const [k, v] of [...buckets].sort((a, b) => b[1] - a[1])) console.log(`BUCKET ${k} ${v}`)
const untaught = [...rows].filter(([k]) => k.startsWith('untaught:'))
console.log(`RESULT untaught_verdicts=${untaught.reduce((a, [, v]) => a + v, 0)} untaught_words=${untaught.length} of_blocked=${blocked} fix_review_lines_outside_population=${offPrefix}`)
const zero = taught.filter((c) => !rows.has(c))
console.log(`RESULT taught_never_used=${zero.length} ${zero.join(',')}`)
