#!/usr/bin/env node
// D13.M3: every `blocked` verdict of the window by class, then by bucket.
// Metric: count of issue comments and reviews on merged pull requests whose trimmed first line parses as
//   `blocked` under web-fix-wave.js's VERDICT_RE, keyed on the class word; untaught = its word is neither in
//   VERDICT_CLASSES nor a VERDICT_ALIASES key, so parseVerdict routes it to `other`.
// Key of the count: the verdict's class word as production's statsHistogram delivers it.
// Hooks: tools/policy/policy_lint.mjs statsHistogram, waveVerdictRe, blockClasses, blockClassAliases.
// Buckets are this harness's own: engineering = the diff's code, tests, mutants or harness is wrong, or the diff
//   turned a check red; record-and-body = a claim, version, carry, root-cause answer, body or comment text is wrong;
//   orchestration = a red, conflict, moved head or stopped seat not named as the diff's own. A red word folds to
//   `ci-red` by the wave's alias map, so it reads orchestration here; red_blocks.py splits those by check run.
// Population: window.json (collect.py): merges first-parent in v10.0.0..3b7bae2f98.
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce.
// Run (repository root): node dev/audit/rounds/round12/D13/s2/block_classes.mjs [--perturb reshape|teach]
//   reshape: the first blocked verdict loses the colon after `Fix review`; blocked and its class fall by 1.
//   teach:   `code-defect` joins VERDICT_CLASSES in memory; untaught falls by that word's row.
// Expected (exact): blocked 421, untaught 72, untaught_code_defect 25; machine linux x86_64, count only.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { statsHistogram, waveVerdictRe, blockClasses, blockClassAliases } from '../../../../../../tools/policy/policy_lint.mjs'

const here = path.dirname(fileURLToPath(import.meta.url))
const wave = fs.readFileSync(path.join(here, '../../../../../../.claude/workflows/web-fix-wave.js'), 'utf8')
const arm = process.argv.includes('--perturb') ? process.argv[process.argv.indexOf('--perturb') + 1] : 'none'
const w = JSON.parse(fs.readFileSync(path.join(here, 'window.json'), 'utf8'))
const taught = blockClasses(arm === 'teach' ? wave.replace('const VERDICT_CLASSES = [', "const VERDICT_CLASSES = [ 'code-defect',") : wave)
const aliases = blockClassAliases(wave)
const re = waveVerdictRe(wave)

if (arm === 'reshape') {
  const v = w.prs.flatMap((p) => p.verdicts).find((x) => re.exec(x.first)?.[3])
  v.first = v.first.replace('Fix review:', 'Fix review')
}

const prs = w.prs.map((p) => ({ pr: String(p.pr), subject: p.title, sha: p.sha }))
const fetched = new Map(w.prs.map((p) => {
  const of = (o, at) => p.verdicts.filter((v) => v.origin === o).map((v) => ({ body: v.first, [at]: v.at }))
  return [String(p.pr), { title: p.title, body: '', comments: of('issue comment', 'created_at'), reviews: of('review', 'submitted_at') }]
}))
const h = statsHistogram(prs, fetched, ['blocked', 'merge'])
const rows = [...h.verdicts].filter(([k]) => k !== 'merge').sort((a, b) => b[1].entries - a[1].entries || a[0].localeCompare(b[0]))

const ENG = new Set(('mutation-vacuous harness null-control class-open metric-gamed architecture-unsound product-tradeoff-regression ungated introduced-red ' +
  'code-defect defect bug regression fix-refuted fix-incomplete functionality-lost lifecycle-leak unguarded-failure platform-defect code-unwired actuator-release release-unaccepted unload-row-written merge-lossy prior-finding-open ' +
  'mutation-survivor mutation-survivors mutant-survives test-gap tests-gap tests-unpinned tests tests-lost tests-frozen test-freeze features-freeze features-crash test-kernel-dependent harness-broken instrument-self-tests ' +
  'golden-stale under-scoped closures-phantom coverage-ratchet frozen-growth').split(' '))
const REC = new Set('claims version carry-missing carry root-cause-unanswered root-cause-detectable root-cause-unrecorded red-unanswered body contract preflight-mismatch record-contradiction caused-by-unwritable caused-by-overbroad land-stale comment-displaced policy-text-broken budget-stale'.split(' '))
const ORC = new Set('ci-red ci-wait ci-pending ci-cancelled conflict head-moved absorb-verify seat-stopped'.split(' '))
// the untaught words that say the product or instrument code is wrong, the class VERDICT_CLASSES has no word for
const DEFECT = new Set('code-defect defect bug regression fix-refuted fix-incomplete functionality-lost lifecycle-leak unguarded-failure platform-defect code-unwired actuator-release release-unaccepted unload-row-written merge-lossy'.split(' '))
const bucket = (k) => (ENG.has(k) ? 'engineering' : REC.has(k) ? 'record_and_body' : ORC.has(k) ? 'orchestration' : 'unbucketed')
const sum = (f) => rows.filter(f).reduce((n, [, c]) => n + c.entries, 0)
const untaught = ([k]) => !taught.includes(k)

console.log('class (entries / pull requests / bucket / taught)')
for (const [k, c] of rows) console.log(`  ${String(c.entries).padStart(3)} / ${String(c.prs.size).padStart(3)}  ${k}  ${bucket(k)}  ${untaught([k]) ? 'UNTAUGHT' : 'taught'}`)
const R = (n, v, u = 'count') => console.log(`RESULT ${n}=${v} ${u}`)
const all = sum(() => true)
R('merges', prs.length); R('merges_with_verdict', h.coverage.verdictPrs.size); R('outside_grammar', h.unclassified.length)
R('verdicts_from_reviews', h.endpoints.get('review')?.entries ?? 0)
R('blocked', all)
R('blocked_per_merge', (all / h.coverage.verdictPrs.size).toFixed(3), 'ratio')
for (const b of ['engineering', 'record_and_body', 'orchestration', 'unbucketed']) R(`bucket_${b}`, sum(([k]) => bucket(k) === b))
R('untaught', sum(untaught)); R('untaught_share', (sum(untaught) / all).toFixed(3), 'ratio'); R('untaught_words', rows.filter(untaught).length)
R('untaught_code_defect', sum((r) => untaught(r) && DEFECT.has(r[0])))
R('taught_code_defect', sum((r) => !untaught(r) && DEFECT.has(r[0])))
// what the 13 aliases fold: verdicts whose written word is an alias key
R('aliased', w.prs.flatMap((p) => p.verdicts).filter((v) => Object.hasOwn(aliases, re.exec(v.first)?.[5] ?? '')).length)
const weeks = new Map()
for (const p of w.prs) for (const v of p.verdicts) { const m = re.exec(v.first); if (!m?.[3]) continue; const d = Date.parse(v.at) / 864e5 / 7 | 0; const c = weeks.get(d) ?? [0, 0]; c[0] += 1; const k = m[5] ?? 'other'; if (!taught.includes(k) && !Object.hasOwn(aliases, k)) c[1] += 1; weeks.set(d, c) }
const ws = [...weeks].sort((a, b) => a[0] - b[0]).map(([, c]) => c)
console.log(`per week (blocked, untaught): ${ws.map((c) => c.join('/')).join(' ')}`)
const cpu = process.cpuUsage(); const th = process.threadCpuUsage?.()
R('thread_factor', th ? ((cpu.user + cpu.system) / (th.user + th.system)).toFixed(2) : 'n/a (counts only)', 'ratio'); R('load1', os.loadavg()[0].toFixed(2), 'load')
