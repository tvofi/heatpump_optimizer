// D13.M1 + D13.M2: first-pass yield, rounds per merge, verdict coverage by class.
//
// Metric: yield = merged PRs whose first verdict is `merge` / merged PRs with a
// verdict; rounds = verdicts per merged PR with one; uncovered = merged PRs with
// no verdict, by title type and author. A count is keyed on the verdict line the
// production reader (`statsHistogram`) delivers, not on an attribute of the PR.
// Two grammars, printed apart: `brief` (^Fix review:\s*(merge|blocked)) and
// `wave` (web-fix-wave.js VERDICT_RE, read through policy_lint.mjs).
// Hooks tools/policy/policy_lint.mjs:statsHistogram, enumerateMerges, waveVerdictRe.
// Run from the export root:  node dev/audit/rounds/round12/D13/s1/yield.mjs [--perturb reshape|type|answer] [--list]
// Input: window.json beside this file (fetch_window.py). Expected values: REPORT.md, exact.
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; counts only, so machine-independent.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { pathToFileURL, fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const lint = await import(pathToFileURL(path.resolve('tools/policy/policy_lint.mjs')))
const W = JSON.parse(fs.readFileSync(path.join(here, 'window.json'), 'utf8'))
const arg = process.argv.indexOf('--perturb')
const perturb = arg > 0 ? process.argv[arg + 1] : null
const R = (n, v, u = 'count') => console.log(`RESULT ${n}=${v} ${u}`)
const BRIEF = /^Fix review:\s*(merge|blocked)/

const bySha = new Map()
for (const c of W.commits) {
  const p = (c.pulls ?? []).find((x) => x.merge_commit_sha === c.sha)
  if (p) bySha.set(c.sha, p.number)
}
const { mode, prs } = lint.enumerateMerges(W.commits, bySha)
if (process.argv.includes('--list')) { for (const { pr } of prs) console.log(`#${pr}`); process.exit(0) }

if (perturb === 'reshape') { // one verdict of a one-verdict PR pushed out of the grammar
  const pr = prs.map(({ pr }) => W.prs[pr]).find((p) => p.lines.filter((l) => BRIEF.test(l.line)).length === 1)
  const l = pr.lines.find((x) => BRIEF.test(x.line))
  l.line = l.line.replace('Fix review: ', 'Fix review: PASS -- ')
}
if (perturb === 'type') for (const { pr } of prs) { // a title that opens with a group id gets the type the class line keys on
  const p = W.prs[pr]; if (!/^([a-z]+)(?:\([^)]*\))?!?:/i.test(p.title)) p.title = `fix: ${p.title}`
}
if (perturb === 'answer') { // one uncovered beat-lane merge gets a verdict comment
  const p = prs.map(({ pr }) => W.prs[pr]).find((x) => x.branch === 'handoff/selftest-absorb' && !x.lines.some((l) => BRIEF.test(l.line)))
  p.lines.push({ origin: 'issue comment', at: p.merged_at, line: `Fix review: merge ${p.head}`, inner: [], by: 'hpo-approver[bot]' })
}
const fetched = new Map(prs.map(({ pr }) => {
  const p = W.prs[pr]
  const of = (origin, at) => p.lines.filter((l) => l.origin === origin).map((l) => ({ body: l.line ?? "", [at]: l.at }))
  return [pr, { title: p.title, body: '', comments: of('issue comment', 'created_at'), reviews: of('review', 'submitted_at') }]
}))
const h = lint.statsHistogram(prs, fetched, ['blocked', 'merge'])

R('commits', W.commits.length); R('merged_prs', prs.length); R('enumeration_mode', mode, ''); R('api_failures', W.api_failures.length)
R('wave_covered', h.coverage.verdictPrs.size); R('wave_first_merge', h.rounds.firstMerge)
R('wave_yield', (h.rounds.firstMerge / h.coverage.verdictPrs.size).toFixed(4), 'ratio')
R('wave_one_round', h.rounds.oneRound)
R('wave_outside_grammar', h.unclassified.length)
for (const u of h.unclassified) console.log(`  outside: ${u}`)
for (const [k, c] of h.endpoints) R(`endpoint[${k}]`, c.entries)
for (const k of ['reverify', 'repair', 'repeat']) R(`later_${k}`, `${h.rounds[k].entries} in ${h.rounds[k].prs.size} PRs`, '')

const lane = (p) => /^records?\//.test(p.branch) ? 'record' : p.branch === 'handoff/selftest-absorb' ? 'absorb' : p.author.startsWith('dependabot') ? 'dependabot' : 'other'
const cls = h.coverage.byClass
R('class_untyped', cls.get('(untyped)')?.window.length ?? 0); R('class_untyped_share', ((cls.get('(untyped)')?.window.length ?? 0) / prs.length).toFixed(3), 'ratio')
const mixed = [...cls].filter(([, c]) => new Set(c.window.map((n) => lane(W.prs[n]))).size > 1)
console.log('  classes holding more than one lane:', mixed.map(([k, c]) => { const m = {}; for (const n of c.window) m[lane(W.prs[n])] = (m[lane(W.prs[n])] ?? 0) + 1; return `${k} ${JSON.stringify(m)}` }).join('; '))
const beat = h.coverage.noVerdict.filter((n) => lane(W.prs[n]) !== 'other')
R('uncovered_beat_lanes', beat.length); R('uncovered_other', h.coverage.noVerdict.length - beat.length)
R('uncovered_other_classes', new Set(h.coverage.noVerdict.filter((n) => lane(W.prs[n]) === 'other').map((n) => [...cls].find(([, c]) => c.window.includes(n))[0])).size)
const rows = prs.map(({ pr }) => {
  const p = W.prs[pr]
  const v = p.lines.filter((l) => BRIEF.test(l.line)).sort((a, b) => a.at.localeCompare(b.at))
  return { pr, p, v, type: /^([a-z]+)(?:\([^)]*\))?!?:/i.exec(p.title)?.[1].toLowerCase() ?? '(untyped)' }
})
const have = rows.filter((r) => r.v.length)
const first = have.filter((r) => /merge$/.test(BRIEF.exec(r.v[0].line)[0]))
const n = have.reduce((a, r) => a + r.v.length, 0)
R('brief_covered', have.length); R('brief_first_merge', first.length); R('brief_yield', (first.length / have.length).toFixed(4), 'ratio')
R('verdicts', n); R('rounds_mean', (n / have.length).toFixed(3), 'verdicts/merge'); R('rounds_max', Math.max(...have.map((r) => r.v.length)), 'verdicts')
const dist = {}; for (const r of have) dist[r.v.length] = (dist[r.v.length] ?? 0) + 1
console.log('  rounds distribution', JSON.stringify(dist))
console.log('  most rounds', have.sort((a, b) => b.v.length - a.v.length).slice(0, 6).map((r) => `#${r.pr}:${r.v.length}`).join(' '))
const late = have.filter((r) => r.v[0].at > r.p.merged_at)
R('first_verdict_after_merge', late.length); if (late.length) console.log('  ', late.map((r) => `#${r.pr}`).join(' '))

const group = (key) => { const m = new Map(); for (const r of rows) { const k = key(r); if (!m.has(k)) m.set(k, []); m.get(k).push(r) } return [...m].sort((a, b) => b[1].length - a[1].length) }
for (const [name, key] of [['type', (r) => r.type], ['author', (r) => r.p.author], ['type|author', (r) => `${r.type}|${r.p.author}`], ['week', (r) => { const d = new Date(r.p.merged_at); d.setUTCDate(d.getUTCDate() - ((d.getUTCDay() + 6) % 7)); return d.toISOString().slice(0, 10) }]]) {
  console.log(`-- by ${name}: merges / no verdict / first=merge of covered / mean rounds`)
  for (const [k, g] of group(key)) {
    const c = g.filter((r) => r.v.length); const f = c.filter((r) => /merge$/.test(BRIEF.exec(r.v[0].line)[0])).length
    console.log(`   ${k}: ${g.length} / ${g.length - c.length} / ${f}/${c.length} / ${c.length ? (c.reduce((a, r) => a + r.v.length, 0) / c.length).toFixed(2) : '-'}`)
  }
}
console.log('-- uncovered, by type')
for (const [k, g] of group((r) => r.type)) { const u = g.filter((r) => !r.v.length); if (u.length) console.log(`   ${k}: ${u.map((r) => `#${r.pr}`).slice(0, 200).join(' ')}`) }
R('uncovered', rows.length - have.length)
R('load1', os.loadavg()[0].toFixed(2)); R('thread_factor', '1.00', '(single-threaded, counts only)')
