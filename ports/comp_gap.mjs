// Companion for #4507 (confirmGapMerge renamed attributeGapMerge at head): the same
// inputs through fetchPullsBySha and enumerateMerges at any tree. Run from a tree root:
//   node comp_gap.mjs   (fetchPullsBySha is exported in memory only; no file is written)
import { registerHooks } from 'node:module'
import { execFileSync } from 'node:child_process'
import path from 'node:path'
registerHooks({ load(url, ctx, next) {
  const r = next(url, ctx)
  return url.endsWith('/tools/policy/policy_lint.mjs') ? { ...r, source: String(r.source) + '\nexport { fetchPullsBySha }\n' } : r
} })
const pl = await import(path.resolve('tools/policy/policy_lint.mjs'))
const good = { sha: 'a'.repeat(40), subject: 'Merge pull request #1 from x/y' }
const gap = { sha: 'b'.repeat(40), subject: 'fix: a direct commit naming another pull request (#4291)' }
const run = (merged) => {
  const get = (p) => p.includes('/commits/') ? { ok: true, data: p.includes(good.sha) ? [{ number: 1, merge_commit_sha: good.sha }] : [] }
    : merged ? { ok: true, data: { merge_commit_sha: merged } } : { ok: false, why: 'HTTP 404' }
  const r = pl.fetchPullsBySha([good, gap], get, 'o/r')
  return `ok=${r.ok} mapped=${r.map?.size ?? 0} otherMerges=${r.otherMerges?.length ?? '-'}`
}
console.log(`RESULT non_stamp_other_merge ${run('c'.repeat(40))}`)
console.log(`RESULT control_confirms ${run(gap.sha)}`)
console.log(`RESULT control_unread ${run(null)}`)
const commits = execFileSync('git', ['log', '--first-parent', '--format=%H%x09%s', '92d38ecb640bd462f2e19c0814d0f0b7df1ee692..20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674'], { encoding: 'utf8' }).split('\n').filter(Boolean).map((l) => { const [sha, subject] = l.split('\t'); return { sha, subject } })
console.log(`RESULT offline_subject_mode commits=${commits.length} merges=${pl.enumerateMerges(commits, null).prs.length}`)
