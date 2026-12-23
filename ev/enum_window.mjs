// reviewer-built driver: production fetchPullsBySha over every first-parent commit v10.0.0..a8912b4682
import fs from 'node:fs'; import { execFileSync } from 'node:child_process'
const [tree, tsv, api] = process.argv.slice(2)
const { __f } = await import(tree + '/tools/policy/policy_lint.mjs')
const commits = fs.readFileSync(tsv, 'utf8').trim().split('\n').map((l) => { const i = l.indexOf('\t'); return { sha: l.slice(0, i), subject: l.slice(i + 1) } })
let gaps = 0
const get = (p) => {
  const m = p.match(/commits\/([0-9a-f]{40})\/pulls$/)
  if (m) return { ok: true, data: JSON.parse(fs.readFileSync(`${api}/${m[1]}.json`, 'utf8')) }
  gaps++
  try { return { ok: true, data: JSON.parse(execFileSync('gh', ['api', p.slice(1)], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })) } } catch (e) { return { ok: false, why: 'gh failed' } }
}
const r = __f(commits, get, 'tvofi/heatpump_optimizer')
const re = /^v\d+\.\d+\.\d+: stamp\b/
const st = commits.filter((c) => re.test(c.subject))
const row = (c) => JSON.parse(fs.readFileSync(`${api}/${c.sha}.json`, 'utf8'))
console.log(`commits=${commits.length} ok=${r.ok} why=${r.why || '-'} mapped=${r.map ? r.map.size : '-'} gap_reads=${gaps} stamps=${st.length} stamps_with_rows=${st.filter((c) => row(c).length).length} stamps_ending_hashN=${st.filter((c) => /\(#\d+\)\s*$/.test(c.subject)).length} empty_nonstamp=${commits.filter((c) => !re.test(c.subject) && !row(c).length).length}`)
