// usage: node h_lint.mjs <tree> [tracked-list-file]  -- each policy_lint.mjs comment statement against executed code/tree.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'
const root = path.resolve(process.argv[2]); const listFile = process.argv[3]
const rd = (p) => fs.readFileSync(path.join(root, p), 'utf8')
const src = rd('tools/policy/policy_lint.mjs')
const fn = (n) => new RegExp(`\\n(?:export )?function ${n}\\([\\s\\S]*?\\n}\\n`).exec(src)[0].replace(/^\nexport /, "\n")
const konst = (n, close) => new RegExp(`\\nconst ${n} = [\\s\\S]*?\\n${close}\\n`).exec(src)[0].replace(/^\nexport /, "\n")
const R = new Function(`${konst('RECORD_CLASS_RES', '\\]')}; return RECORD_CLASS_RES`)()
const E = new Function(`${konst('POLICY_DIR_EXCLUDE', '\\]')}; return POLICY_DIR_EXCLUDE`)()
const V = new Function(`${/const VERDICT_CLASSES = \[[\s\S]*?\n\]/.exec(rd('.claude/workflows/web-fix-wave.js'))[0]}; return VERDICT_CLASSES`)()
console.log('record_res', R.length, 'policy_dir_exclude', E.length, 'verdict_classes', V.length)
// failed fetch through the REAL fetchWindow and cache functions; ghGet fails on demand
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'h-')), cache = path.join(tmp, 'c.json')
let fail = false
const ok = () => fail ? { ok: false, why: 'HTTP 502' } : { ok: true, data: [] }
const mk = new Function('fs', 'windowKey', 'ghGet', 'ghGetList', 'repoSlug', `${fn('fetchWindow')}${fn('readWindowCache')}${fn('writeWindowCache')}${fn('fetchWindowShared')}; return fetchWindowShared`)
const share = mk(fs, (s) => s, ok, ok, () => 'o/r')
share([{ pr: 1 }], 's', cache); const before = Object.keys(JSON.parse(fs.readFileSync(cache)).prReads)
fail = true; const r = share([{ pr: 1 }, { pr: 2 }], 's', cache)
console.log('failed fetch: fetchError', r.fetchError, 'cache keys before', before.length, 'after', Object.keys(JSON.parse(fs.readFileSync(cache)).prReads).length)
// URL interpolation: real fetchPullsBySha with a recording get
const urls = []
new Function('resolvePrFromCommit', 'confirmGapMerge', 'ghGet', 'repoSlug', `${fn('fetchPullsBySha')}; return fetchPullsBySha`)(() => null, null, null, null)([{ sha: 'abc123def', subject: 'x' }], (u) => { urls.push(u); return { ok: true, data: [] } }, 'o/r')
console.log('urls', urls.join(' '))
// namedDocMatches over REAL tracked non-prose extensions
const NOT = new Function(`${konst('NOT_A_DOCUMENT', '\\]\\)')}; return NOT_A_DOCUMENT`)()
const PATH_RE = new Function(`return ${/\nconst PATH_RE = (.*)\n/.exec(src)[1]}`)()
const named = new Function('path', 'NOT_A_DOCUMENT', 'PATH_RE', `${fn('namedDocMatches')}; return namedDocMatches`)(path, NOT, PATH_RE)
const tracked = listFile ? fs.readFileSync(listFile, 'utf8').split('\n').filter(Boolean) : []
const data = ['jpg', 'jsonl', 'gz', 'csv', 'patch', 'woff2', 'css', 'jsx']
for (const x of data) { const f = tracked.find((p) => p.toLowerCase().endsWith('.' + x)); if (f) console.log('named', x, JSON.stringify(named(`see ${f} here`))) }
const noext = tracked.filter((p) => !path.basename(p).includes('.'))
console.log('extensionless tracked', noext.length, 'outside dev/audit/rounds', noext.filter((p) => !p.startsWith('dev/audit/rounds/')).length, noext.filter((p) => !p.startsWith('dev/audit/rounds/')).map((p) => path.basename(p)).join(' '))
console.log('mdc rule copies', fs.readdirSync(path.join(root, '.cursor/rules')).filter((f) => f.endsWith('.mdc')).length)
for (const w of ['governance.yml', 'pr-contract.yml']) console.log('red step in', w, rd('.github/workflows/' + w).includes('name: List the red checks at this head'))
console.log('fixer.md names token file', rd('dev/governance/roles/fixer.md').includes('identity-author.token'), '| CLAUDE.md has phrase', /fourth\s+definition/.test(rd('CLAUDE.md')))
fs.rmSync(tmp, { recursive: true })
