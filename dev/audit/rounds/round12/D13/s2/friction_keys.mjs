#!/usr/bin/env node
// D13.M6: what a `## Friction` rule id names.
// Metric: per entry `policy_lint.mjs`'s frictionEntries parses from a merged body, its id with the `#` anchor dropped
//   names each `--budgets` path that is, or ends in `/` and, the id, the id plus `.md`, or the id plus `/SKILL.md`:
//   one path is that file, several an ambiguous row, none its own row.
// Key of the count: the id frictionEntries delivers and the paths `--budgets` prints. `bare_role_resolves` counts the
//   dev/governance/roles/*.md contracts whose bare name production's frictionResolves takes for the contract, which
//   policyKeyIndex's own comment says none is ("A ROLE CONTRACT'S BARE NAME IS NOT CLAIMED").
// Hooks: tools/policy/policy_lint.mjs frictionEntries, frictionResolves (policyKeyIndex, BRIEF_FILE), cmdBudgets.
// Population: window.json (collect.py): merges first-parent in v10.0.0..3b7bae2f98.
// Run (repository root): node dev/audit/rounds/round12/D13/s2/friction_keys.mjs [--perturb ambiguous|bare|canonical|roles]
//   ambiguous: the first accepted entry spelled `ratchet-budgets.md` becomes `README.md`; it leaves the one-file rows
//     for the ambiguous one.  bare: it becomes `ratchet-budgets`; no file's count moves.
//   canonical: `--budgets` prints a rule where CLAUDE.md puts it, dev/governance/rules/; accepted_unnamed falls.
//   roles: BRIEF_FILE also matches the contracts' present directories, edited in memory; bare_role_resolves goes to 0.
// Machine linux x86_64, counts only. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce.
// Expected (exact): entries 432, one_file 175, ambiguous 0, accepted_unnamed 23, bare_role_resolves 11 of 18.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { execFileSync } from 'node:child_process'
import { registerHooks } from 'node:module'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const root = path.join(here, '../../../../../..')
const arm = process.argv.includes('--perturb') ? process.argv[process.argv.indexOf('--perturb') + 1] : 'none'
const LINT = path.join(root, 'tools/policy/policy_lint.mjs')
if (arm === 'roles') {
  registerHooks({ load(url, ctx, next) {
    const r = next(url, ctx)
    if (!url.endsWith('/tools/policy/policy_lint.mjs')) return r
    const was = 'const BRIEF_FILE = /^tools\\/audit\\/briefs\\//'
    const src = String(r.source)
    if (!src.includes(was)) throw new Error('BRIEF_FILE not found')
    return { ...r, source: src.replace(was, 'const BRIEF_FILE = /^(?:tools\\/audit\\/briefs|dev\\/governance\\/(?:roles|dimensions))\\//') }
  } })
}
const { frictionEntries, frictionResolves } = await import(LINT)

let paths = execFileSync('node', [LINT, '--budgets'], { cwd: root, encoding: 'utf8' }).split('\n')
  .map((l) => /^(\S+\.md)\s+\d+\s/.exec(l)?.[1]).filter(Boolean)
if (arm === 'canonical') paths = paths.map((p) => p.replace(/^\.claude\/rules\//, 'dev/governance/rules/'))
const names = (k) => paths.filter((p) => [k, `${k}.md`, `${k}/SKILL.md`].some((s) => p === s || p.endsWith(`/${s}`)))

const w = JSON.parse(fs.readFileSync(path.join(here, 'window.json'), 'utf8'))
const rows = w.prs.flatMap((p) => frictionEntries(p.friction ?? '').map((e) => ({ pr: p.pr, at: p.merged_at, id: e.id })))
if (arm === 'ambiguous' || arm === 'bare') {
  rows.find((r) => r.id === 'ratchet-budgets.md').id = arm === 'bare' ? 'ratchet-budgets' : 'README.md'
}
for (const r of rows) {
  r.key = r.id?.replace(/#.*$/, '') ?? null
  r.files = r.key ? names(r.key) : []
  r.accepted = r.id ? frictionResolves(r.id) : false
}
const n = (f) => rows.filter(f).length
const R = (k, v, u = 'count') => console.log(`RESULT ${k}=${v} ${u}`)

const per = new Map()
for (const r of rows) {
  const row = r.files.length === 1 ? r.files[0] : r.files.length ? '(ambiguous)' : r.id ? '(names no file)' : '(unparsed)'
  if (!per.has(row)) per.set(row, new Map())
  per.get(row).set(r.key, (per.get(row).get(r.key) ?? 0) + 1)
}
const total = (m) => [...m.values()].reduce((a, b) => a + b, 0)
for (const [f, m] of [...per].sort((a, b) => total(b[1]) - total(a[1]))) {
  console.log(`${String(total(m)).padStart(4)}  ${f}: ${[...m].sort((a, b) => b[1] - a[1]).map(([k, c]) => `${k} ${c}`).join(', ')}`)
}
R('budget_paths', paths.length); R('bodies_with_entries', new Set(rows.map((r) => r.pr)).size)
R('entries', rows.length); R('one_file', n((r) => r.files.length === 1)); R('ambiguous', n((r) => r.files.length > 1))
R('no_file', n((r) => r.id && !r.files.length)); R('unparsed', n((r) => !r.id))
R('one_file_share', (n((r) => r.files.length === 1) / rows.length).toFixed(3), 'ratio')
// the id vocabulary was tied to frictionResolves on main at a19c1a0304, 2026-12-18T08:09:06Z
const late = (r) => r.at > '2026-12-18T08:09:06Z'
R('late_entries', n(late)); R('late_accepted', n((r) => late(r) && r.accepted)); R('late_one_file', n((r) => late(r) && r.files.length === 1))
const lost = rows.filter((r) => r.accepted && r.files.length !== 1)
R('accepted_unnamed', lost.length); R('accepted_unnamed_canonical_rule_path', lost.filter((r) => r.key.startsWith('dev/governance/rules/')).length)
R('late_accepted_unnamed', lost.filter(late).length)
const refused = rows.filter((r) => !r.accepted && r.files.length === 1)
R('one_file_refused', refused.length); console.log(`  refused spellings: ${[...new Set(refused.map((r) => r.id))].join(' ')}`)

const roles = fs.readdirSync(path.join(root, 'dev/governance/roles')).filter((f) => f.endsWith('.md')).map((f) => f.slice(0, -3))
const taken = roles.filter((r) => frictionResolves(r))
R('role_contracts', roles.length); R('bare_role_resolves', taken.length)
console.log(`  taken for the contract: ${taken.join(' ')}\n  left verbatim: ${roles.filter((r) => !taken.includes(r)).join(' ')}`)
const bareOf = (r) => roles.filter((x) => r.key === x || (r.key?.startsWith(`${x}-`) && !r.key.includes('.md'))).sort((a, b) => b.length - a.length)[0]
const bare = rows.filter((r) => bareOf(r))
R('bare_role_entries', bare.length); R('bare_role_entries_filed_on_contract', bare.filter((r) => r.accepted).length)
console.log(`  filed: ${bare.filter((r) => r.accepted).map((r) => `#${r.pr} ${r.id}`).join(', ')}`)
const cpu = process.cpuUsage(); const th = process.threadCpuUsage?.()
R('thread_factor', th ? ((cpu.user + cpu.system) / (th.user + th.system)).toFixed(2) : 'n/a (counts only)', 'ratio'); R('load1', os.loadavg()[0].toFixed(2), 'load')
