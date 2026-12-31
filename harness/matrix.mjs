// usage: node matrix.mjs <tree root> : every report shape times every launch, over the committed audit-find.js.
// Every reply of a seat numbers its one finding 01, under a title of its own (the hardest case for a merge).
import fs from 'node:fs'; import path from 'node:path'
const root = process.argv[2]
const src = fs.readFileSync(path.join(root, '.claude/workflows/audit-find.js'), 'utf8').replace(/^export const meta/m, 'const meta')
const read = (f) => JSON.parse(fs.readFileSync(path.join(root, f)))
const scopes = read('dev/audit/config/scopes.json'), ledger = read('dev/audit/config/rotation.json')
const AF = Object.getPrototypeOf(async function () {}).constructor
const clone = (x) => JSON.parse(JSON.stringify(x))
const COUNTS = Object.keys(scopes.D5.seats).flatMap((k) => ['M1', 'M2', 'M3', 'M4'].map((m) => `D5-${k} ${m} ${m === 'M4' || ['s1', 's2'].includes(k) ? 2 : 0}`)).join('\n')
const FULL = (id, prompt) => {
  const [dim, key] = id.replace(/-twin$/, '').split('-')
  const own = new Set(scopes[dim].seats[key].flatMap((b) => b.steps))
  const at = prompt.indexOf('not reached in your steps: '); const carry = at < 0 ? [] : JSON.parse(prompt.slice(at + 27, prompt.indexOf('. Answer each by its id', at)))
  return { dimension: dim, baseline_sha: 'b'.repeat(40), report_path: `R/${id}`, exposure: '', unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [],
    coverage: scopes[dim].steps.filter((s) => own.has(s)).map((s) => ({ step: `${dim}.${s}`, enumerator: 'e', universe: 2, examined: 2, not_reached: [], evidence: 'x', redispatched: carry.filter((c) => c.step === `${dim}.${s}`).map((c) => ({ item: c.id, state: 'examined' })) })) }
}
async function drive(a, plan = {}, origin = {}) {
  const calls = [], n = {}, sent = []
  const agent = async (prompt, o) => {
    const l = o.label; calls.push({ l, prompt })
    if (l === 'prepare') return { exportDir: '/x', worktrees: new Proxy({}, { get: (_, k) => (k === 'toJSON' ? undefined : `/w/${String(k)}`) }), python: 'p', node: 'n', rotation_ok: true, scopes_ok: true, scopes_rc: 0, scopes_out: '', seat_counts: COUNTS }
    if (/^D\w+-s\d+(-twin)?$/.test(l)) {
      const r = FULL(l, prompt); if (!plan[l]) return r
      const f = plan[l][n[l] = n[l] ?? 0] ?? null; n[l]++
      if (!f) return null
      const title = `${l}/${a.tag ?? 'run'}/${n[l]}`
      r.findings = [{ id: `${l.replace(/-twin$/, '')}-${l.endsWith('-twin') ? 71 : '01'}`, scope: l.replace(/-twin$/, ''), step: r.coverage[0].step, class_guess: 'new', severity: 'low', title }]
      sent.push(title); f(r); return r
    }
    if (l.startsWith('collect-')) { // carries out the prompt it is given, in both versions' wording
      const b = l.slice(8); const obj = JSON.parse(/trailing newline\): (\{.*\})\. Commit and push/s.exec(prompt)[1])
      if (/keep every entry of reports the object below does not name/.test(prompt) && origin[b]) obj.reports = { ...origin[b].reports, ...obj.reports }
      origin[b] = clone(obj); return { branch: 'b', commit: 'c' }
    }
    if (l === 'gather') { const b = /gatherer of box (\w+)/.exec(prompt)[1]; return origin[b] ? { reports: clone(origin[b].reports), absent_boxes: [] } : { reports: {}, absent_boxes: [b] } }
    if (l === 'leads') return { report_path: 'l', findings: [], non_findings: [], harnesses: [], converted: [], closed: [] }
    if (l === 'quiet') return { quiet_path: 'q', d3_confirmed: [], ungated: [] }
    if (l === 'intake') return { branch: 'i', registered: [], rejected: [] }
    throw new Error(l)
  }
  let out, error = ''
  try { out = await new AF('args', 'agent', 'pipeline', 'parallel', 'phase', 'log', src)({ round: 13, baseline: 'b'.repeat(40), repo: '/repo', scopes, rotation: ledger, debug_bundle: ['i=/o/1.json', 'j=/o/2.json'], ...a }, agent, (xs, f) => Promise.all(xs.map((x) => f(x))), (fs) => Promise.all(fs.map((f) => f())), () => {}, () => {}) } catch (e) { error = e.message }
  const ip = calls.find((c) => c.l === 'intake')?.prompt.split('The accepted findings: ')[1] ?? ''
  return { out, error, sent, origin, titles: new Set([...ip.matchAll(/"title":"([^"]+)"/g)].map((m) => m[1])), intake: !!ip }
}
const first = (r, o) => { r.coverage[0] = { ...r.coverage[0], ...o } }
const SHAPES = { whole: () => {}, short: (r) => first(r, { examined: 1, not_reached: ['left'] }), 'closed and unfinished': (r) => { r.unfinished = [{ step: r.coverage[0].step, what: 'gate not run' }] }, 'universe 0': (r) => first(r, { universe: 0, examined: 0 }), 'counts do not close': (r) => first(r, { examined: 1 }), none: null }
const LAUNCH = {
  'first launch': async (f, S) => [await drive({}, { [S]: [f, null] })],
  retry: async (f, S) => [await drive({}, { [S]: [SHAPES['counts do not close'], f] })],
  deferred: async (f, S) => [await drive({ defer: [S] }, { [S]: [f, null] })],
  relaunch: async (f, S, B) => { const o = {}; const a = await drive({ tag: 'a' }, { [S]: [SHAPES.short] }, o); const b = await drive({ tag: 'b', box: B, left: { [S]: ['left'] } }, { [S]: [f, f] }, o); return [a, b, await drive({ from: 'intake' }, {}, o)] },
}
LAUNCH.twin = (f) => LAUNCH['first launch'](f, 'D3-s1-twin')
LAUNCH['twin, relaunch'] = (f) => LAUNCH.relaunch(f, 'D3-s1-twin', 'B14')
let bad = 0, cells = 0
const cell = async (name, shape, launch, S, B, closes) => {
  const runs = await LAUNCH[launch](SHAPES[shape], S, B); const end = runs.at(-1)
  const id = launch.startsWith('twin') ? 'D3-s1-twin' : S
  const sent = runs.flatMap((r) => r.sent), lost = sent.filter((t) => !end.titles.has(t))
  const open = Object.hasOwn(end.out?.open ?? {}, id), missing = (end.out?.missing ?? []).includes(id), error = runs.map((r) => r.error).find(Boolean) ?? ''
  const others = [...Object.keys(end.out?.open ?? {}), ...(end.out?.missing ?? [])].filter((x) => x !== id).length
  const ok = !error && !lost.length && (closes ? !open && !missing : open || missing) && !others
  cells++; if (!ok) bad++
  console.log(`| ${name} | ${launch} | ${sent.length} | ${lost.length} | ${open ? 'open' : ''}${open && missing ? ', ' : ''}${missing ? 'missing' : ''}${!open && !missing ? 'closed' : ''} | ${end.intake ? 'ran' : 'refused'} | ${ok ? 'ok' : 'BAD'}${error ? ` ${error.slice(0, 80)}` : ''} |`)
}
console.log('| report | launch | findings returned | absent from intake | the seat ends | intake | |\n|---|---|---|---|---|---|---|')
// `none` in a retry or a relaunch keeps the first report, whose ground is short: open.
for (const shape of Object.keys(SHAPES)) for (const launch of Object.keys(LAUNCH)) await cell(shape, shape, launch, 'D3-s1', 'B14', shape === 'whole')
for (const launch of ['first launch', 'deferred']) { // the enumerator prints 0 for this seat's M1: its 0 stands
  await cell('universe 0, the enumerator prints 0 (D5-s3.M1)', 'universe 0', launch, 'D5-s3', 'B3', true)
}
console.log(`\n${cells} cells, ${bad} bad`)
