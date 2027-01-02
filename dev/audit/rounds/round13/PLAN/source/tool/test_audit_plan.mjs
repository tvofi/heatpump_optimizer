// Each refusal of audit-plan.js against a planted fault, with agent() stubbed.
//   node test_audit_plan.mjs
import { readFileSync } from 'node:fs'
const src = readFileSync(new URL('./audit-plan.js', import.meta.url), 'utf8').replace('export const meta', 'const meta')
const AsyncFunction = (async () => {}).constructor
const S = 'a'.repeat(40)
const P = 'b'.repeat(40)
const seats = [{ id: 's1', out: 'survey/s1.tsv', rows: 3 }, { id: 's2', out: 'survey/s2.md' }]
const base = { seats, attacks: seats, round: 13, repo: '/r', fork: '9b111749abb', work: '/w', previous_sha: P }
const good = {
  'read/inputs': { settled: true, cards: 2, open_groups: 3, findings: 9 },
  'survey/s1': { file: 'f', asked: 3, answered: 3 }, 'survey/s2': { file: 'g', asked: 1, answered: 1 },
  'attack/s1': { file: 'f', asked: 3, answered: 3 }, 'attack/s2': { file: 'g', asked: 1, answered: 1 },
  'plan/architect': { done: true, projected_dS: 23 }, 'plan/answer': { points: 2, answered: 2 },
  'plan/publish': { sha: S, plan_rc: 0, lint_rc: 0, objective_rc: 0, pushed: true, readback: S },
  'review/1': { verdict: 'approve', sha: S, points: [] }, 'review/record': { sha: P },
}
const run = async (args, over = {}) => {
  const table = { ...good, ...over }
  const calls = []
  const agent = async (prompt, o) => { calls.push([o.label, prompt]); const v = table[o.label]; return typeof v === 'function' ? v(prompt) : v === undefined ? null : v }
  const parallel = (fs) => Promise.all(fs.map((f) => f().catch(() => null)))
  const fn = new AsyncFunction('args', 'agent', 'parallel', 'phase', 'log', src)
  try { return { out: await fn(args, agent, parallel, () => {}, () => {}), calls } } catch (e) { return { err: e.message, calls } }
}
let n = 0
let failed = 0
const t = (name, ok, got) => { n += 1; if (!ok) failed += 1; console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${name}${ok ? '' : ` :: ${got}`}`) }
const refuses = async (name, want, args, over) => { const r = await run(args, over); t(`${name} -> ${want}`, (r.err ?? '').includes(want), r.err ?? 'it passed') }

const whole = await run(base)
t('the sound round runs to its verdict', whole.out?.verdict_sha === P && whole.out.review.verdict === 'approve', whole.err)
t('no prompt carries the live roster as a path to write', whole.calls.every(([, p]) => !/write[^.]*dev\/programme\/rosters\/wave/i.test(p)))
t('the contract is the only source of the target', whole.calls.every(([, p]) => !/22\.[27]/.test(p)))
for (const k of ['round', 'repo', 'fork', 'work', 'previous_sha']) await refuses(`no ${k}`, `args.${k} is required`, { ...base, [k]: undefined })
await refuses('a fork that is no sha', 'args.fork is required', { ...base, fork: 'main' })
await refuses('a stage it does not know', 'args.stage', { ...base, stage: 'moves' })
await refuses('a delta with no late finding', 'args.late is required', { ...base, delta: true })
await refuses('last round not settled', 'is not settled', base, { 'read/inputs': { ...good['read/inputs'], settled: false, reason: 'absent' } })
await refuses('an empty register', 'an empty input is a wrong path', base, { 'read/inputs': { ...good['read/inputs'], findings: 0 } })
await refuses('a null read', 'the read failed', base, { 'read/inputs': null })
await refuses('a seat list cut off', 'does not parse as JSON', { ...base, seats: '[{"id":' })
await refuses('a seat list that is an object', 'not an array', { ...base, seats: {} })
await refuses('no seat', 'names no seat', { ...base, seats: [] })
await refuses('a seat with no answer file', 'without its id', { ...base, seats: [{ id: 's1' }] })
await refuses('a silent survey seat', 'returned nothing (s2)', base, { 'survey/s2': null })
await refuses('a pack that lost a finding', 's1 did not answer every row', base, { 'survey/s1': { file: 'f', asked: 3, answered: 2 } })
await refuses('a seat that read a shorter pack', 's1 did not answer every row', base, { 'survey/s1': { file: 'f', asked: 2, answered: 2 } })
await refuses('an unfinished plan', 'did not finish the plan', base, { 'plan/architect': { done: false, projected_dS: 1 } })
await refuses('attack points unanswered', 'unanswered', base, { 'plan/answer': { points: 3, answered: 2 } })
for (const k of ['plan_rc', 'lint_rc', 'objective_rc']) await refuses(`${k} of 1`, `${k} is 1`, base, { 'plan/publish': { ...good['plan/publish'], [k]: 1 } })
await refuses('a short sha published', 'not a 40-hex commit', base, { 'plan/publish': { ...good['plan/publish'], sha: 'abc' } })
await refuses('an origin that reads another commit', 'origin reads', base, { 'plan/publish': { ...good['plan/publish'], readback: P } })
await refuses('a verdict on another tree', 'answered for', base, { 'review/1': { verdict: 'approve', sha: P, points: [] } })
await refuses('a silent reviewer', 'an absent verdict approves nothing', base, { 'review/1': null })
const two = await run(base, { 'review/1': { verdict: 'revise', sha: S, points: ['x'] }, 'review/revise-1': { sha: P, addressed: ['x'] }, 'review/2': { verdict: 'revise', sha: P, points: ['x'] }, 'review/revise-2': { sha: S, addressed: ['x'] }, 'review/3': { verdict: 'revise', sha: S, points: ['x'] } })
t('two revisions at most, then the owner', two.out?.revisions === 2 && two.out.owner_decision === true && !two.calls.some(([l]) => l === 'review/revise-3'), two.err)
const sess = await run({ ...base, architect: 'session', stage: 'survey' })
t('the survey stage alone starts no architect', sess.out && !sess.calls.some(([l]) => l.startsWith('plan/')), sess.err)
console.log(`audit-plan test: ${n} checks, ${failed} failed`)
process.exit(failed ? 1 : 0)
