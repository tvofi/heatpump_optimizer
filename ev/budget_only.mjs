// Reviewer's probe: checkBudgets alone, on the tree in cwd.
import { pathToFileURL } from 'node:url'
const m = await import(pathToFileURL(process.cwd() + '/tools/policy/policy_lint.mjs').href)
const f = m.checkBudgets(m.policyFiles())
for (const x of f) console.log(`${x.severity} ${x.where}: ${x.message}`)
console.log(`RESULT budget_findings=${f.length}`)
