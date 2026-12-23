// policy_lint.mjs comment statements, each held to the code or tree it describes.
// Metric: statements contradicted by the value the code or the export yields (`false_statements`).
// Run (export root): PYTHONPATH=tests/hastub node dev/audit/rounds/round12/D5/s10/lint_claims.mjs [--perturb]
// Expected at baseline 3b7bae2f984d, exact: lint_claims.out. Machine: 4-core Linux x86_64, node 22.
// Key: the derived value (a list's length, a function's return over planted input, a file's text); a statement
// counts only while the comment still makes it. Hooks tools/policy/policy_lint.mjs:RECORD_CLASS_RES, POLICY_DIR_EXCLUDE,
// fetchWindowShared, namedDocMatches, run from their own source text. Perturbation (--perturb, in memory): the lists are cut to the
// stated length and fetchWindowShared writes only on success; false_statements falls by exactly 5.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
const PERTURB = process.argv.includes('--perturb')
const c0 = process.cpuUsage()
const read = (p) => fs.readFileSync(p, 'utf8')
const F = 'tools/policy/policy_lint.mjs'
let src = read(F), wave = read('.claude/workflows/web-fix-wave.js')
const flat = src.replace(/\n\s*\/\/ ?/g, ' ').replace(/\s+/g, ' ')
const list = (name) => {
  const m = new RegExp(`const ${name} = \\[\\n([\\s\\S]*?)\\n\\]`).exec(src)
  return m[1].split('\n').filter((l) => /^\s*\//.test(l) && !/^\s*\/\//.test(l))
}
const fn = (name) => new RegExp(`\\nfunction ${name}\\([\\s\\S]*?\\n}\\n`).exec(src)[0]
const walk = (d, out = []) => {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name)
    if (e.name === '__pycache__' || e.name === 'node_modules' || e.name === '.git' || p === 'dev/audit/rounds') continue
    if (e.isDirectory()) walk(p, out); else out.push(p)
  }
  return out
}
const tree = walk('.'), base = (p) => path.basename(p)
const bare = tree.filter((p) => !base(p).includes('.'))
const rules = tree.filter((p) => /^\.cursor\/rules\/[^/]+\.mdc$/.test(p)).length
let classes = [...new Set(/const VERDICT_CLASSES = \[([^\]]*)\]/.exec(wave)[1].match(/'[a-z][a-z0-9-]*'/g))].length
let recs = list('RECORD_CLASS_RES').length, excl = list('POLICY_DIR_EXCLUDE').length
let shared = fn('fetchWindowShared')
if (PERTURB) {
  classes = 11; recs = 3; excl = 1
  shared = shared.replace(/\n  writeWindowCache/, '\n  if (!out.fetchError) writeWindowCache')
}
// A failed fetch over a complete cache: the statement says only a complete fetch is written.
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lc-')), cache = path.join(tmp, 'c.json')
const windowKey = (s) => s
const mk = new Function('fs', 'windowKey', 'fetchWindow', `${fn('readWindowCache')}${fn('writeWindowCache')}${shared}; return fetchWindowShared`)
const share = mk(fs, windowKey, null)
share([{ pr: 1 }], 'v', cache, () => ({ fetched: new Map([[1, 'read']]), fetchError: null }))
const before = Object.keys(JSON.parse(read(cache)).prReads).length
share([{ pr: 1 }, { pr: 2 }], 'v', cache, () => ({ fetched: new Map(), fetchError: 'HTTP 502' }))
const after = Object.keys(JSON.parse(read(cache)).prReads).length
fs.rmSync(tmp, { recursive: true })
const NOT = new Set([...new RegExp('const NOT_A_DOCUMENT = new Set\\(\\[([\\s\\S]*?)\\n\\]\\)').exec(src)[1].matchAll(/'([^']+)'/g)].map((m) => m[1]))
const named = new Function('path', 'NOT_A_DOCUMENT', 'PATH_RE', `${fn('namedDocMatches')}; return namedDocMatches`)(path, NOT, /[A-Za-z0-9_./-]+\.[A-Za-z0-9]+\b/g)
const invented = named('see docs/data.zzdata for it')
const wf = tree.filter((p) => p.startsWith('.github/workflows/') && read(p).includes('List the red checks at this head')).map(base)
const rows = [
  ['the stamp carries a copy of the same three regexes', 'of the same three regexes (`tools/release/stamp.py`', recs !== 3, `RECORD_CLASS_RES has ${recs}`],
  ['...and the acceptance arm repeats it', 'the same three regexes (node and python with no import between them)', recs !== 3, `RECORD_CLASS_RES has ${recs}`],
  ['the wave script teaches eleven block classes', 'also teaches eleven BLOCK CLASSES', classes !== 11, `VERDICT_CLASSES has ${classes}`],
  ['POLICY_DIR_EXCLUDE is the one deliberate exclusion', 'The one deliberate exclusion:', excl !== 1, `it has ${excl}`],
  ['only a complete fetch is written to the window cache', 'only a complete fetch is written', after !== before, `${before} cached read(s) before a failed fetch, ${after} after`],
  ['the tree has exactly three extensionless files', 'The tree has exactly three extensionless tracked files', bare.length !== 3, `${bare.length}: ${bare.map(base).sort().join(' ')}`],
  ['...and the resolver seam repeats it', 'the three extensionless tracked files are exactly', bare.length !== 3, `${bare.length}`],
  ['governance.yml supplies `red`', 'The CI wiring that supplies `red` -- `.github/workflows/governance.yml`', !wf.includes('governance.yml'), `the step is in ${wf}`],
  ['fixer.md takes the token from an identity file', 'fixer.md takes it from `~/.zcode/identity-author.token`', !read('dev/governance/roles/fixer.md').includes('identity-author.token'), 'fixer.md does not name it'],
  ['`duplicates` would refuse all five rule copies', 'makes `duplicates` refuse all five', rules !== 5, `.cursor/rules holds ${rules}`],
  ['a URL interpolates only a pull-request number', 'The only interpolation into a URL is a pull-request number', /\/commits\/\$\{sha\}\/pulls/.test(fn('fetchPullsBySha')), 'fetchPullsBySha interpolates a commit SHA'],
  ['the commits file is read only by the Dependabot arm', 'read only by the Dependabot arm', /ours && Array\.isArray\(commits\)/.test(src), 'the licence arm reads `commits` too'],
  ['the scan reports prose extensions only', 'Prose extensions only: a destination that is not a document is not', invented.length > 0, `namedDocMatches keeps ${JSON.stringify(invented)}`],
  ['CLAUDE.md says a fourth definition of policy is a defect', 'CLAUDE.md\'s "a fourth definition of what is policy is its own defect"', !read('CLAUDE.md').includes('fourth definition'), 'CLAUDE.md does not say it'],
]
let bad = 0
for (const [what, phrase, wrong, saw] of rows) {
  const says = flat.includes(phrase)
  if (!says) console.log(`  GONE  ${what}`)
  else { bad += wrong; console.log(`  ${wrong ? 'FALSE' : 'ok   '} ${what} -- ${saw}`) }
}
console.log(`RESULT statements=${rows.length} statements\nRESULT false_statements=${bad} statements`)
console.log(`RESULT cpu=${((process.cpuUsage(c0).user) / 1e6).toFixed(2)} s\nRESULT thread_factor=1.000\nRESULT load1=${os.loadavg()[0].toFixed(2)}`)
console.log(`RESULT swapins=${/^pswpin (\d+)/m.exec(fs.existsSync('/proc/vmstat') ? read('/proc/vmstat') : 'pswpin 0')?.[1] ?? 0}`)
