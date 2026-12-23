#!/usr/bin/env node
// The enumerators of D13.M3 and D13.M6: one item per line. Metric: none; the universe block_classes.mjs and
// friction_keys.mjs measure. Hooks: policy_lint.mjs waveVerdictRe (blocked), frictionEntries (friction).
// Run (repository root): node dev/audit/rounds/round12/D13/s2/universe.mjs blocked|friction
// Expected (exact): blocked 421 lines, friction 432 lines. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce.
import fs from 'node:fs'
import { waveVerdictRe, frictionEntries } from '../../../../../../tools/policy/policy_lint.mjs'

const w = JSON.parse(fs.readFileSync(new URL('window.json', import.meta.url), 'utf8'))
const re = waveVerdictRe()
for (const p of w.prs) {
  if (process.argv[2] === 'friction') for (const e of frictionEntries(p.friction ?? '')) console.log(`#${p.pr} ${e.id ?? '(unparsed)'}: ${e.event}`)
  else for (const v of p.verdicts) { const m = re.exec(v.first); if (m?.[3]) console.log(`#${p.pr} ${v.at} ${m[4]} ${m[5] ?? 'other'}`) }
}
