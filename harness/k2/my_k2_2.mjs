#!/usr/bin/env node
// Verifier V2 (independent) for D13-k2-2. Run from repo root: node my_k2_2.mjs [policy_lint path]
// Metric: per role contract R in `git ls-files 'dev/governance/roles/*.md'`, ids
//   {R, R-step-5, R.md, dev/governance/roles/R.md} are sent through the PRODUCTION CLI
//   `policy_lint.mjs --normalize-friction-keys` (stdin -> "id\tkey"), and through the
//   exported frictionResolves (the pr-body acceptance). verbatim = key === id.
//   key_untracked = key is a path-shaped string not in `git ls-files` output.
//   moved = R's live path is a `new` in tests/layout.json (read here directly).
import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
const lint = path.resolve(process.argv[2] ?? 'tools/policy/policy_lint.mjs')
const { frictionResolves } = await import(lint)
const tracked = new Set(execFileSync('git', ['ls-files'], { encoding: 'utf8', maxBuffer: 1<<28 }).split('\n'))
const roles = execFileSync('git', ['ls-files', 'dev/governance/roles/*.md'], { encoding: 'utf8', maxBuffer: 1<<28 }).split('\n').filter(Boolean)
const L = JSON.parse(fs.readFileSync('tests/layout.json', 'utf8'))
const movedNew = new Set([...(L.retired ?? []), ...(L.lifted ?? [])].map((e) => e?.new))
const ids = []
for (const r of roles) { const b = path.basename(r, '.md'); ids.push(b, `${b}-step-5`, `${b}.md`, r) }
const out = execFileSync('node', [lint, '--normalize-friction-keys'], { input: ids.join('\n') + '\n', encoding: 'utf8', maxBuffer: 1<<28 })
const key = new Map(out.split('\n').filter(Boolean).map((l) => l.split('\t')))
let c = { bareVerb: 0, sufVerb: 0, keyUntracked: 0, moved: 0, splitAgree: 0, accBare: 0, accSuf: 0, accMd: 0, accLive: 0 }
for (const r of roles) {
  const b = path.basename(r, '.md'); const mv = movedNew.has(r) || movedNew.has(path.dirname(r) + '/')
  const kb = key.get(b), ks = key.get(`${b}-step-5`), km = key.get(`${b}.md`), kl = key.get(r)
  const bv = kb === b, sv = ks === `${b}-step-5`, un = !tracked.has(km)
  c.bareVerb += bv; c.sufVerb += sv; c.keyUntracked += un; c.moved += mv; c.splitAgree += (mv === bv && mv === un)
  const a = [b, `${b}-step-5`, `${b}.md`, r].map((i) => frictionResolves(i))
  c.accBare += a[0]; c.accSuf += a[1]; c.accMd += a[2]; c.accLive += a[3]
  console.log(`${b.padEnd(18)} moved=${mv ? 1 : 0} bare->${kb} step5->${ks} md->${km}${un ? ' [untracked]' : ''} live->${kl} accept(bare,step5,md,live)=${a.map(Number).join('')}`)
}
console.log(`RESULT contracts=${roles.length} moved=${c.moved} bare_verbatim=${c.bareVerb} step5_verbatim=${c.sufVerb} md_key_untracked=${c.keyUntracked} moved_predicts_split=${c.splitAgree} accept_bare=${c.accBare} accept_step5=${c.accSuf} accept_md=${c.accMd} accept_live=${c.accLive}`)
