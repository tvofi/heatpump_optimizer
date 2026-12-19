#!/usr/bin/env node
// R12 D13 s2 M6 -- the role-name guard of the friction keyer, per role contract.
// Run (from repo root): node dev/audit/rounds/round12/D13/s2/m6_role_guard.mjs
//   HPO_POLICY_LINT=<path under tools/policy/> selects a perturbed copy of policy_lint.mjs.
// Universe: `git ls-files dev/governance/roles/*.md` (one role contract per line).
// Instrumented symbol: policy_lint.mjs frictionKey (via statsHistogram's friction map),
//   whose guard BRIEF_FILE = /^tools\/audit\/briefs\// is documented (policyKeyIndex comment)
//   as "a bare or suffix-qualified role name stays verbatim" for every role contract.
// Count key: per contract, whether frictionKey(<bare>) and frictionKey(<bare>-step-1) resolve to
//   a path (RESOLVED) or stay verbatim (VERBATIM). The documented rule predicts VERBATIM for all.
// pr_body_accepts_suffixed: policy_lint.mjs frictionResolves(<bare>-step-1), the pr-body contract's acceptance.
// RESULT: contracts, bare_resolved, suffixed_resolved, filed_under_missing_path.
import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
const mod = path.resolve(process.env.HPO_POLICY_LINT ?? 'tools/policy/policy_lint.mjs')
const { statsHistogram, blockClasses, frictionResolves } = await import(mod)
const key = (id) => [...statsHistogram([{ pr: 1 }], new Map([[1, { body: `## Friction\n- ${id}: contradiction: x`, comments: [], reviews: [], title: '' }]]), blockClasses()).friction.keys()][0]
const roles = execFileSync('git', ['ls-files', 'dev/governance/roles/*.md'], { encoding: 'utf8' }).split('\n').filter(Boolean)
const tracked = { has: (p) => execFileSync('git', ['ls-files', '--', p], { encoding: 'utf8' }).trim() === p }
let bare = 0, suf = 0, missing = 0, accepted = 0
for (const r of roles) {
  const b = path.basename(r, '.md')
  const k1 = key(b), k2 = key(`${b}-step-1`), k3 = key(`${b}.md`)
  const res1 = k1 !== b, res2 = k2 !== `${b}-step-1`
  bare += res1; suf += res2
  const acc = frictionResolves(`${b}-step-1`); accepted += acc
  const miss = !tracked.has(k3) && !fs.existsSync(k3); missing += miss
  console.log(`ROLE ${b.padEnd(18)} bare=${res1 ? 'RESOLVED' : 'VERBATIM'} suffixed=${res2 ? 'RESOLVED' : 'VERBATIM'} pr_body_accepts_suffixed=${acc} file_id_key=${k3}${miss ? ' (NOT IN TREE)' : ''}`)
}
console.log(`RESULT contracts=${roles.length} bare_resolved=${bare} suffixed_resolved=${suf} filed_under_missing_path=${missing} pr_body_accepts_suffixed=${accepted}`)
