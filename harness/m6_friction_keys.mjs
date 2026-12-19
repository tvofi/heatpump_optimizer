#!/usr/bin/env node
// R12 D13 s2 M6 -- the friction histogram's keys.
// Run (from repo root): node dev/audit/rounds/round12/D13/s2/m6_friction_keys.mjs <window.json> [--respell <from>=<to>]
// Population: every `## Friction` entry of every merged PR body in the window, parsed by
//   policy_lint.mjs frictionEntries (the contract's own parser; instrumented symbol).
// Brief rule (D13.md M6): rule id k, `#` anchor and surrounding backticks dropped, names each
//   `--budgets` path p with p==k, p ends in "/"+k, p==k+".md" or ends "/"+k+".md", or p ends
//   "/"+k+"/SKILL.md" (or ==k+"/SKILL.md"). One path: names that file. Several: ambiguous row.
//   None: names-no-file row. Unparsed entry (id null): unparsed row.
// Count key: the entry's id as written in the body. Compared per entry with the key
//   policy_lint.mjs statsHistogram (frictionKey) files it under: DIVERGE lines.
// Perturbation: --respell a=b rewrites id a to b in every entry before both readers run.
import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
import { frictionEntries, statsHistogram, blockClasses } from '../../../../../../tools/policy/policy_lint.mjs'
const args = process.argv.slice(2)
const W = JSON.parse(fs.readFileSync(args[0], 'utf8'))
const i = args.indexOf('--respell'); const [rFrom, rTo] = i < 0 ? [null, null] : args[i + 1].split('=')
const budgetOut = execFileSync('node', ['tools/policy/policy_lint.mjs', '--budgets'], { encoding: 'utf8' })
const paths = budgetOut.split('\n').map((l) => /^(\S+)\s+\d+\s+\d+\s+\d+\s+\d+/.exec(l)?.[1]).filter(Boolean)
const CODEFENCE = /^\s*(```|~~~)/
function section(body) {
  let cur = null, inF = false; const out = []
  for (const line of String(body).split('\n')) {
    if (CODEFENCE.test(line)) inF = !inF
    const m = inF ? null : /^##\s+(.+?)\s*$/.exec(line)
    if (m) { cur = m[1]; continue }
    if (cur === 'Friction') out.push(line)
  }
  return out.join('\n').trim()
}
const names = (id) => {
  const k = id.replace(/^`+|`+$/g, '').replace(/#.*$/, '').trim()
  return paths.filter((p) => p === k || p.endsWith('/' + k) || p === k + '.md' || p.endsWith('/' + k + '.md') || p === k + '/SKILL.md' || p.endsWith('/' + k + '/SKILL.md'))
}
const keyOf = (line) => {
  const h = statsHistogram([{ pr: 1 }], new Map([[1, { body: '## Friction\n' + line, comments: [], reviews: [], title: '' }]]), blockClasses())
  return [...h.friction.keys()][0] ?? null
}
const rows = { one: 0, ambiguous: 0, none: 0, unparsed: 0 }
const perFile = new Map(); const amb = new Map(); const noneIds = new Map(); const diverge = []
let entries = 0, prsWith = 0
for (const [n, p] of Object.entries(W.prs)) {
  if (!p) continue
  const es = frictionEntries(section(p.body))
  if (es.length) prsWith++
  for (const e of es) {
    entries++
    let line = e.line, id = e.id
    if (id && rFrom && id.replace(/^`+|`+$/g, '') === rFrom) { line = line.replace(rFrom, rTo); id = id.replace(rFrom, rTo) }
    if (!id) { rows.unparsed++; continue }
    const hit = names(id)
    const fk = keyOf(line)
    const brief = hit.length === 1 ? hit[0] : hit.length ? `(ambiguous:${id})` : `(none:${id})`
    if (hit.length === 1) {
      rows.one++
      const m = perFile.get(hit[0]) ?? new Map(); m.set(id, (m.get(id) ?? 0) + 1); perFile.set(hit[0], m)
    } else if (hit.length) { rows.ambiguous++; amb.set(id, (amb.get(id) ?? 0) + 1) }
    else { rows.none++; noneIds.set(id, (noneIds.get(id) ?? 0) + 1) }
    const briefKey = hit.length === 1 ? hit[0] : null
    if ((briefKey ?? null) !== (paths.includes(fk) ? fk : null)) diverge.push(`#${n} id=${id} brief=${brief} frictionKey=${fk}`)
  }
}
const parsed = entries - rows.unparsed
console.log(`RESULT prs=${Object.keys(W.prs).length} prs_with_friction=${prsWith} entries=${entries} budgets_paths=${paths.length}`)
console.log(`RESULT names_one_file=${rows.one} ambiguous=${rows.ambiguous} names_no_file=${rows.none} unparsed=${rows.unparsed} share_one=${(rows.one / Math.max(1, entries)).toFixed(3)} share_one_of_parsed=${(rows.one / Math.max(1, parsed)).toFixed(3)}`)
for (const [f, m] of [...perFile].sort((a, b) => [...b[1].values()].reduce((x, y) => x + y) - [...a[1].values()].reduce((x, y) => x + y)))
  console.log(`FILE ${f} ${[...m].map(([s, c]) => `${s}=${c}`).join(' ')}`)
for (const [k, c] of amb) console.log(`AMBIGUOUS ${k}=${c} -> ${names(k).join(',')}`)
for (const [k, c] of [...noneIds].sort((a, b) => b[1] - a[1])) console.log(`NONE ${k}=${c}`)
console.log(`RESULT diverge=${diverge.length}`)
for (const d of diverge) console.log(`DIVERGE ${d}`)
