// node friction_dump.mjs <repo-root> <cache.json> <regex>: each merged PR body's `## Friction`
// lines whose policy_lint frictionKey matches <regex> (keyed by the tool's own statsHistogram).
import fs from 'fs'
import path from 'path'
const [root, cacheFile, pat] = process.argv.slice(2)
const pl = await import(path.join(root, 'tools/policy/policy_lint.mjs'))
const cache = JSON.parse(fs.readFileSync(cacheFile, 'utf8'))
const rx = new RegExp(pat)
for (const [prs, f] of Object.entries(cache.prReads)) {
  const pr = Number(prs)
  const h = pl.statsHistogram([{ pr }], new Map([[pr, f]]), [])
  const keys = [...h.friction.keys()].filter((k) => rx.test(k))
  if (!keys.length) continue
  const body = String(f.body ?? '')
  const at = body.search(/^## Friction\s*$/m)
  const sec = at < 0 ? '' : body.slice(at).split(/\n## /)[0]
  console.log(`=== #${pr} ${String(f.title).slice(0, 80)} [${keys.join(', ')}]`)
  console.log(sec.split('\n').slice(1).filter((l) => l.trim()).map((l) => '  ' + l.slice(0, 420)).join('\n'))
}
