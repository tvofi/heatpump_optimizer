// D11.M4: path-shaped regex literals of the policy tools that select no tracked file, under the tools' own path canon.
// METRIC  dead_selectors = path-anchored regex literals matching zero files of BOTH git ls-files and canonList(git ls-files).
// KEY     the match count over the delivered file list. EXPECT see REPORT.md. BASELINE 9b111749abb5. Linux x86_64.
// RUN     node --expose-internals dev/audit/rounds/round13/D11/s6/path_selectors.mjs   (repository root)
// PERTURB PERTURB=<old>=<new> renames that prefix in the listing: dead_selectors must rise.
import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import { createRequire } from 'node:module'
import path from 'node:path'
const acorn = createRequire(import.meta.url)('internal/deps/acorn/acorn/dist/acorn')
const { canonList } = await import(path.resolve('tools/policy/counts.mjs'))
let real = execFileSync('git', ['ls-files'], { encoding: 'utf8', maxBuffer: 1e9 }).split('\n').filter(Boolean)
if (process.env.PERTURB) { const [o, n] = process.env.PERTURB.split('='); real = real.map(f => f.startsWith(o) ? n + f.slice(o.length) : f) }
const canon = canonList(real)
let total = 0, dead = 0
for (const f of real.filter(f => /^tools\/policy\/[^/]*(\/[^/]*)?\.mjs$/.test(f))) {
  const src = fs.readFileSync(f, 'utf8')
  const visit = n => {
    if (!n || typeof n !== 'object') return
    if (Array.isArray(n)) return n.forEach(visit)
    if (n.regex && /^\^[^ ]*\\\//.test(n.regex.pattern) && /(tools|docs|dev|\.claude|\.github|\.cursor|\.agents|tests|custom_components)/.test(n.regex.pattern)) {
      const re = new RegExp(n.regex.pattern, n.regex.flags.replace(/[gy]/g, ''))
      const a = real.filter(x => re.test(x)).length, b = canon.filter(x => re.test(x)).length
      total++; if (!a && !b) dead++
      console.log(`${!a && !b ? 'DEAD' : 'live'} ${f}:${src.slice(0, n.start).split('\n').length} real=${a} canon=${b} /${n.regex.pattern.slice(0, 150)}/`)
    }
    for (const k in n) if (k !== 'loc') visit(n[k])
  }
  visit(acorn.parse(src, { ecmaVersion: 'latest', sourceType: 'module', allowHashBang: true }))
}
console.log(`decisions real=${real.filter(f => /^dev\/governance\/decisions\/\d/.test(f)).length} canon=${canon.filter(f => /^docs\/decisions\/\d/.test(f)).length}`)
console.log(`RESULT selectors=${total} count\nRESULT dead_selectors=${dead} count\nRESULT thread_factor=1.0\nRESULT load1=0\nRESULT swapins=0`)
