// usage: node drive.mjs <tree root>
import fs from 'node:fs'; import path from 'node:path'
const root = process.argv[2]
const src = fs.readFileSync(path.join(root, '.claude/workflows/audit-find.js'), 'utf8').replace(/^export const meta/m, 'const meta')
const scopes = JSON.parse(fs.readFileSync(path.join(root, 'dev/audit/config/scopes.json')))
const ledger0 = JSON.parse(fs.readFileSync(path.join(root, 'dev/audit/config/rotation.json')))
const AF = Object.getPrototypeOf(async function () {}).constructor
const CNT = Object.fromEntries((process.env.COUNTS ?? '').split('\n').filter(Boolean).map((l) => { const [a, b, n] = l.split(' '); return [`${a} ${b}`, Number(n)] }))
const clone = (x) => JSON.parse(JSON.stringify(x))
const FULL = (id, prompt) => { // a whole closed report, answering its carry
  const dim = id.split('-')[0]; const base = id.replace(/-twin$/, ''); const key = base.split('-')[1]
  const named = new Set(scopes[dim].seats[key].flatMap((b) => b.steps))
  const at = prompt.indexOf('not reached in your steps: '); let carry = []
  if (at >= 0) { const e = prompt.indexOf('. Answer each by its id', at); carry = JSON.parse(prompt.slice(at + 27, e)) }
  return { dimension: dim, baseline_sha: 'b'.repeat(40), report_path: `R/${id}/REPORT.md`, exposure: '', unfinished: [], findings: [], non_findings: [], harnesses: [], leads: [],
    coverage: scopes[dim].steps.filter((s) => named.has(s)).map((s) => ({ step: `${dim}.${s}`, enumerator: 'e', ...((u) => ({ universe: u, examined: u }))(CNT[`${base} ${s}`] || 2), not_reached: [], evidence: 'x', redispatched: carry.filter((c) => c.step === `${dim}.${s}`).map((c) => ({ item: c.id, state: 'examined' })) })) }
}
export const finding = (scope, n) => ({ id: `${scope}-${String(n).padStart(2, '0')}`, scope, step: `${scope.split('-')[0]}.M1`, class_guess: 'new', severity: 'low', title: `t${n}` })
// seats: {id: [fn(report, prompt)|null, ...]} one per dispatch, the last repeated; origin: {box: {missing, reports}}; reading: 'object' | 'reports'
export async function drive(a, { seats = {}, origin = {}, reading = 'reports', quiet, ledger = ledger0 } = {}) {
  const calls = [], logs = [], n = {}
  const agent = async (prompt, o) => {
    const l = o.label; calls.push({ label: l, prompt })
    if (l === 'prepare') return { exportDir: '/x', worktrees: new Proxy({}, { get: (_, k) => k === 'toJSON' ? undefined : `/w/${String(k)}` }), python: 'p', node: 'n', rotation_ok: true, scopes_ok: true, scopes_rc: 0, seat_counts: process.env.COUNTS ?? "", scopes_out: '' }
    if (/^D\w+-s\d+(-twin)?$/.test(l)) {
      const plan = seats[l]; const i = (n[l] = (n[l] ?? 0) + 1) - 1
      const r = FULL(l, prompt); if (!plan) return r
      const p = plan[Math.min(i, plan.length - 1)]; return p === null ? null : (p(r, prompt) ?? r)
    }
    if (l.startsWith('collect-')) {
      const b = l.slice(8); const obj = JSON.parse(/with exactly this object \(two-space indent, trailing newline\): (\{.*\})\. Commit and push/s.exec(prompt)[1])
      const keep = /keep every entry (of reports the object below does not name|whose seat is not a key)/.test(prompt) && origin[b]
      if (keep) {
        const nm = new Set([...Object.keys(obj.reports), ...(reading === 'object' && !/keeps its entry/.test(prompt) ? obj.missing : [])])
        if (/every finding of the old one/.test(prompt)) for (const [k, v] of Object.entries(obj.reports)) for (const f of origin[b].reports[k]?.findings ?? []) if (!v.findings.some((g) => g.id === f.id)) v.findings.push(f)
        const reports = { ...Object.fromEntries(Object.entries(origin[b].reports).filter(([k]) => !nm.has(k))), ...obj.reports }
        origin[b] = { box: b, missing: [...new Set([...origin[b].missing, ...obj.missing])].filter((x) => !reports[x]), reports }
      } else origin[b] = obj
      origin[b] = clone(origin[b]); return { branch: 'b', commit: 'c' }
    }
    if (l === 'gather') { const b = /gatherer of box (\w+)/.exec(prompt)[1]; return origin[b] ? { reports: clone(origin[b].reports), absent_boxes: [] } : { reports: {}, absent_boxes: [b] } }
    if (l === 'leads') return { report_path: 'l', findings: [], non_findings: [], harnesses: [], converted: [], closed: [] }
    if (l === 'quiet') return quiet === undefined ? { quiet_path: 'q', d3_confirmed: [], ungated: [] } : quiet
    if (l === 'intake') return { branch: 'i', registered: [], rejected: [] }
    throw new Error('label ' + l)
  }
  let out, error = ''
  try { out = await new AF('args', 'agent', 'pipeline', 'parallel', 'phase', 'log', src)({ round: 13, baseline: 'b'.repeat(40), repo: '/repo', scopes, rotation: ledger, ...a }, agent, async (xs, f) => Promise.all(xs.map((x) => f(x))), async (fs) => Promise.all(fs.map((f) => f())), () => {}, (m) => logs.push(m)) } catch (e) { error = e.message }
  const ip = calls.find((c) => c.label === 'intake')?.prompt ?? ''
  const acc = ip ? [...ip.split('The accepted findings: ')[1].matchAll(/"id":"([^"]+)"/g)].map((m) => m[1]) : null
  return { out, error, calls, logs, n, origin, accepted: acc }
}
export { scopes, ledger0, src }
