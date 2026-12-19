// usage: (cd <tree> && node <this>)  -- runs brief_lint's playbook arm (lintPlaybook) on dev/audit/README.md of the cwd tree
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'
const m = await import(pathToFileURL(path.resolve('tools/policy/brief_lint.mjs')).href)
const f = m.lintPlaybook('(playbook)', fs.readFileSync('dev/audit/README.md', 'utf8'), [])
for (const x of f) console.log(`${x.severity} ${x.message}`.slice(0, 200))
console.log(`RESULT playbook_findings=${f.length} errors=${f.filter((x) => /err/i.test(x.severity)).length}`)
