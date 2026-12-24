// node analyze.mjs <repo-root> <cache.json> <out.tsv>
// Per merged PR in a policy_lint --stats window cache: merge time, every parsable
// verdict (time, word, head) in written order, and the friction keys the body files.
import fs from 'fs'
import path from 'path'
import { execFileSync } from 'child_process'
const [root, cacheFile, outFile] = process.argv.slice(2)
const pl = await import(path.join(root, 'tools/policy/policy_lint.mjs'))
const cache = JSON.parse(fs.readFileSync(cacheFile, 'utf8'))
const re = pl.waveVerdictRe(fs.readFileSync(path.join(root, '.claude/workflows/web-fix-wave.js'), 'utf8'))
const reads = cache.prReads
const shaOf = new Map()
for (const [sha, prs] of cache.pullsBySha.map) for (const p of [].concat(prs)) shaOf.set(Number(p.number ?? p), sha)
const lines = []
for (const [prs, f] of Object.entries(reads)) {
  const pr = Number(prs)
  const sha = shaOf.get(pr)
  let merged = ''
  if (sha) { try { merged = execFileSync('git', ['-C', root, 'show', '-s', '--format=%cI', sha], { encoding: 'utf8' }).trim() } catch {} }
  const rows = []
  for (const [field, at] of [['comments', 'created_at'], ['reviews', 'submitted_at']]) for (const c of f[field] ?? []) rows.push({ body: c.body, at: c[at] })
  rows.sort((a, b) => String(a.at ?? '').localeCompare(String(b.at ?? '')))
  const vs = []
  for (const r of rows) {
    const first = String(r.body ?? '').trim().split('\n')[0]
    // The wave grammar is anchored at `^Fix review:`, so it alone selects verdict lines.
    const m = re.exec(first)
    if (!m) continue
    const word = m[1] ? m[1] : m[5] ? m[5].toLowerCase() : 'other'
    vs.push(`${r.at}|${word}|${(m[1] ? m[2] : m[4]).slice(0, 10)}`)
  }
  const h = pl.statsHistogram([{ pr }], new Map([[pr, f]]), [])
  const fr = [...h.friction.entries()].map(([k, v]) => `${k}=${v.entries}`)
  const title = String(f.title ?? '').replace(/\t/g, ' ')
  lines.push([pr, merged, title.slice(0, 90), vs.join(' ; '), fr.join(' ; ')].join('\t'))
}
fs.writeFileSync(outFile, lines.join('\n') + '\n')
console.log(`${lines.length} PRs -> ${outFile}`)
