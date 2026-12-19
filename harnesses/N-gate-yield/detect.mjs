#!/usr/bin/env node
// D14 detector, class N-gate-yield.
//
// Property: no governance (non-engineering) block class blocks more fix-review
//   verdicts in a window than the largest engineering defect class does.
// Command (from a tree root, offline):
//   HPO_PLANDATA=$(mktemp -d) node harnesses/N-gate-yield/detect.mjs --repo . \
//     [--window <window.json>] [--lib <tree>]
//   --window defaults to the newest verdict snapshot the tree carries,
//   dev/audit/rounds/round11/D13/s2/window.json (window v7.1.0..92d38ecb);
//   --lib (default --repo) is where policy_lint.mjs, web-fix-wave.js and the
//   bucket tables are read from.
// Count key: each blocked verdict (issue comment or review whose first line parses
//   under tools/policy/policy_lint.mjs:waveVerdictRe), classified by
//   policy_lint.mjs:statsHistogram's class word; buckets are the tables of
//   dev/audit/rounds/round11/D13/s2/block_classes.mjs (BUCKET, UNTAUGHT_BUCKET),
//   evaluated from that file, not copied.
// Seam: every non-engineering class word with >= 1 blocked verdict in the window.
// Instance: a seam whose count exceeds the largest engineering class count.
// Output: `SEAM <word> bucket=<b> count=<n> engineering_max=<m> instance|below`,
//   then `RESULT seams=<N> instances=<M>`, plus engineering_max and the
//   record-and-body bucket total.
import fs from 'node:fs'
import path from 'node:path'

const argv = process.argv.slice(2)
const opt = (k, d) => (argv.includes(k) ? argv[argv.indexOf(k) + 1] : d)
const repo = path.resolve(opt('--repo', '.'))
const lib = path.resolve(opt('--lib', repo))
const win = path.resolve(repo, opt('--window', 'dev/audit/rounds/round11/D13/s2/window.json'))
process.chdir(lib)
const L = await import(path.join(lib, 'tools/policy/policy_lint.mjs'))
const tsrc = fs.readFileSync(path.join(lib, 'dev/audit/rounds/round11/D13/s2/block_classes.mjs'), 'utf8')
const seg = tsrc.slice(tsrc.indexOf('const BUCKET = {'), tsrc.indexOf('const bucketOf'))
const { BUCKET, UNTAUGHT_BUCKET } = new Function(`${seg}; return { BUCKET, UNTAUGHT_BUCKET }`)()
const bucketOf = (w) => Object.entries(BUCKET).find(([, ws]) => ws.includes(w))?.[0] ?? UNTAUGHT_BUCKET[w] ?? 'untaught (unbucketed)'

const snap = JSON.parse(fs.readFileSync(win, 'utf8'))
const merges = snap.merges.map((m) => ({ ...m, pr: String(m.pr) }))
const prs = merges.map((m) => ({ pr: m.pr, sha: m.sha, subject: m.subject }))
const full = new Map(merges.map((m) => [m.pr, {
  body: m.body, title: m.title,
  comments: m.comments.map((c) => ({ body: c.body ?? c.first, created_at: c.created_at, id: c.id })),
  reviews: m.reviews.map((r) => ({ body: r.body ?? r.first, submitted_at: r.submitted_at, id: r.id })),
}]))
const classes = L.blockClasses()
const h = L.statsHistogram(prs, full, classes)
const rows = [...h.verdicts.entries()].filter(([w]) => w !== 'merge').map(([w, c]) => [w, c.entries])
const engMax = Math.max(0, ...rows.filter(([w]) => bucketOf(w) === 'engineering').map(([, n]) => n))
const engTop = rows.filter(([w, n]) => bucketOf(w) === 'engineering' && n === engMax).map(([w]) => w)
let seams = 0, inst = 0
for (const [w, n] of rows.filter(([w]) => bucketOf(w) !== 'engineering').sort((a, b) => b[1] - a[1])) {
  seams++
  const i = n > engMax
  inst += i
  console.log(`SEAM ${w} bucket=${bucketOf(w)} count=${n} engineering_max=${engMax} ${i ? 'instance' : 'below'}`)
}
const rb = rows.filter(([w]) => bucketOf(w) === 'record-and-body').reduce((s, [, n]) => s + n, 0)
console.log(`WINDOW ${snap.since}..${String(snap.head).slice(0, 12)} merges=${prs.length} blocked=${rows.reduce((s, [, n]) => s + n, 0)}`)
console.log(`RESULT engineering_max=${engMax} (${engTop.join(',')})`)
console.log(`RESULT record_and_body_total=${rb}`)
console.log(`RESULT seams=${seams} instances=${inst}`)
