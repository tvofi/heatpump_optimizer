// METRIC (D13.M6): over the `## Friction` entries of merged pull requests of <since>..baseline, per rule id k (`#` anchor
//   dropped), the `--budgets` paths P that k names: P is k, or ends in `/` and k, k.md or k/SKILL.md. One path: that file;
//   several: AMBIGUOUS; none: UNNAMED. Reported: share naming one file, and per file each spelling's count.
//   Second number: entries per 100 merges before and after commit 860a9d61df (#4345, the id refusal), by merge order.
// Command (repo root): node dev/audit/rounds/round13/D13/s2/friction_keys.mjs <snapshot.jsonl> [since=v11.0.0]
// Hooks policy_lint.mjs:frictionEntries (the ids), :frictionKey (production's own key beside this one), `--budgets` (the paths).
// EXPECTED, exact, since v11.0.0: merges=197 entries=2 one_file=2 ambiguous=0 unnamed=0.
// PERTURBATION (built in): one accepted entry's id re-spelled `README.md` -> ambiguous +1; `ratchet-budgets.md`,
//   `ratchet-budgets` and an unbackticked spelling of one id -> the same one file.
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B8, 4 cores.
import { execFileSync } from 'node:child_process'
import { loadLint, snapshot, population, tail, BASE } from './lib.mjs'
const [file, since = 'v11.0.0'] = process.argv.slice(2)
const L = await loadLint()
const paths = execFileSync('node', ['tools/policy/policy_lint.mjs', '--budgets'], { encoding: 'utf8' }).split('\n').slice(1)
  .map((l) => /^(\S+)\s+\d+\s+\S+\s+\d+/.exec(l)?.[1]).filter(Boolean)
const names = (id) => { const k = id.replace(/#.*$/, ''); return paths.filter((p) => p === k || [k, `${k}.md`, `${k}/SKILL.md`].some((t) => p.endsWith(`/${t}`))) }
const P = population(L, snapshot(file, since))
const entriesOf = (f) => L.frictionEntries(L.sections(String(f.body ?? '')).get('Friction') ?? '')
const count = (fetched) => {
  const c = { entries: 0, one: 0, ambiguous: 0, unnamed: 0, unparsed: 0, byFile: new Map(), odd: new Map() }
  for (const { pr } of P.prs) for (const e of entriesOf(fetched.get(pr))) {
    c.entries++
    if (!e.id) { c.unparsed++; continue }
    const n = names(e.id); const cls = n.length === 1 ? 'one' : n.length ? 'ambiguous' : 'unnamed'
    c[cls]++
    if (cls === 'one') { const m = c.byFile.get(n[0]) ?? new Map(); m.set(e.id, (m.get(e.id) ?? 0) + 1); c.byFile.set(n[0], m) } else c.odd.set(`${cls} ${e.id}`, (c.odd.get(`${cls} ${e.id}`) ?? 0) + 1)
  }
  return c
}
const c = count(P.fetched)
for (const [f, m] of [...c.byFile].sort()) console.log(`FILE ${f}  ${[...m].map(([k, n]) => `${k}=${n}`).join(' ')}  production-key=${L.frictionKey([...m.keys()][0])}`)
for (const [k, n] of c.odd) console.log(`ROW ${k} n=${n}`)
console.log(`RESULT budget_paths=${paths.length} files`)
console.log(`RESULT merges=${P.prs.length} merges`)
console.log(`RESULT api_failures=${P.api_failures} reads`)
for (const k of ['entries', 'one', 'ambiguous', 'unnamed', 'unparsed']) console.log(`RESULT ${k === 'one' ? 'one_file' : k}=${c[k]} entries`)
console.log(`RESULT one_file_share=${c.entries ? (c.one / c.entries).toFixed(3) : 'n/a'} ratio`)
// Rate either side of the id refusal; a window inside round 12 lies wholly after it.
const after = new Set(execFileSync('git', ['rev-list', `860a9d61df..${BASE}`], { encoding: 'utf8' }).split('\n'))
for (const [name, on] of [['before', false], ['after', true]]) {
  const prs = P.prs.filter((p) => after.has(p.sha) === on)
  const es = prs.map((p) => [p.pr, entriesOf(P.fetched.get(p.pr)).length])
  const sect = prs.filter((p) => L.sections(String(P.fetched.get(p.pr).body ?? '')).has('Friction')).length
  const n = es.reduce((a, [, x]) => a + x, 0)
  const keys = new Map(); for (const { pr } of prs) for (const id of new Set(entriesOf(P.fetched.get(pr)).map((e) => L.frictionKey(e.id ?? '(unlabelled)')))) keys.set(id, (keys.get(id) ?? 0) + 1)
  console.log(`RESULT ${name}_refusal_merges=${prs.length} merges`)
  console.log(`RESULT ${name}_refusal_with_section=${sect} merges`)
  console.log(`RESULT ${name}_refusal_entries=${n} entries`)
  console.log(`RESULT ${name}_refusal_merges_with_entry=${es.filter(([, x]) => x).length} merges`)
  console.log(`RESULT ${name}_refusal_resolvable=${prs.flatMap((p) => entriesOf(P.fetched.get(p.pr))).filter((e) => e.id && L.frictionResolves(e.id)).length} entries`)
  console.log(`RESULT ${name}_refusal_keys_at_threshold=${[...keys.values()].filter((x) => x >= 3).length} keys`)
}
const swap = (id) => {
  const m = new Map(P.fetched); const pr = P.prs.find((p) => entriesOf(P.fetched.get(p.pr)).some((e) => e.id))?.pr
  const f = m.get(pr); const e = entriesOf(f).find((x) => x.id)
  m.set(pr, { ...f, body: f.body.replace(e.id, id) }); return count(m)
}
for (const id of ['README.md', 'ratchet-budgets.md', 'ratchet-budgets']) { const q = swap(id); console.log(`RESULT perturbed_${id}_ambiguous=${q.ambiguous} entries`); console.log(`RESULT perturbed_${id}_on_ratchet_file=${[...(q.byFile.get('dev/governance/rules/ratchet-budgets.md') ?? new Map()).values()].reduce((a, b) => a + b, 0)} entries`) }
tail()
