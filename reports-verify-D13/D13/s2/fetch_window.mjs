// Metric: none of its own. Writes the window snapshot block_classes.mjs and friction_keys.mjs read.
// Reads, per first-parent commit of <since>..<baseline>: /commits/<sha>/pulls; per merged pull request:
// /pulls/<n>, every page of /issues/<n>/comments and of /pulls/<n>/reviews. One JSONL line per item, flushed;
// an item already in the file is skipped, so a killed run resumes.
// Command (repo root): node dev/audit/rounds/round13/D13/s2/fetch_window.mjs <out.jsonl> [since=v11.0.0]
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B8, 4 cores. Needs `gh api`.
import fs from 'node:fs'
import { execFile, execFileSync } from 'node:child_process'
const BASE = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
const SLUG = 'tvofi/heatpump_optimizer'
const [out, since = 'v11.0.0'] = process.argv.slice(2)
const have = new Map()
if (fs.existsSync(out)) for (const l of fs.readFileSync(out, 'utf8').split('\n')) if (l) { const r = JSON.parse(l); have.set(r.key, r) }
const once = (p) => new Promise((res) => execFile('gh', ['api', p], { maxBuffer: 1 << 28 }, (e, so, se) =>
  res(e ? { ok: false, why: String(se).slice(0, 160) } : { ok: true, data: JSON.parse(so) })))
async function get(p) { let r; for (let i = 0; i < 4; i++) { r = await once(p); if (r.ok) return r; await new Promise((s) => setTimeout(s, 1500 * (i + 1))) } return r }
async function pages(p) {
  const all = []
  for (let n = 1; ; n++) {
    const r = await get(`${p}?per_page=100&page=${n}`)
    if (!r.ok) throw new Error(`${p}: ${r.why}`)
    all.push(...r.data)
    if (r.data.length < 100) return all
  }
}
let failures = 0
async function pool(items, fn, n = 8) {
  const q = [...items]
  await Promise.all(Array.from({ length: n }, async () => {
    while (q.length) { const it = q.shift(); try { const r = await fn(it); have.set(r.key, r); fs.appendFileSync(out, JSON.stringify(r) + '\n'); console.log(r.key) } catch (e) { failures++; console.log('FAIL', e.message) } }
  }))
}
const commits = execFileSync('git', ['log', '--first-parent', '--format=%H%x09%s', `${since}..${BASE}`], { encoding: 'utf8' })
  .split('\n').filter(Boolean).map((l) => ({ sha: l.split('\t')[0], subject: l.slice(41) }))
await pool(commits.filter((c) => !have.has(`c:${c.sha}`)), async (c) => {
  const r = await get(`repos/${SLUG}/commits/${c.sha}/pulls`)
  if (!r.ok) throw new Error(r.why)
  return { key: `c:${c.sha}`, ...c, pulls: r.data.map((p) => ({ number: p.number, merge_commit_sha: p.merge_commit_sha, merged_at: p.merged_at, base: { ref: p.base.ref } })) }
})
const prs = new Set(commits.flatMap((c) => {
  const m = /Merge pull request #(\d+)/.exec(c.subject)
  return [...(have.get(`c:${c.sha}`)?.pulls ?? []).map((p) => p.number), ...(m ? [Number(m[1])] : [])]
}))
await pool([...prs].filter((n) => !have.has(`p:${n}`)), async (n) => {
  const p = await get(`repos/${SLUG}/pulls/${n}`)
  if (!p.ok) throw new Error(p.why)
  const slim = (at) => (c) => ({ body: c.body, [at]: c[at], user: c.user?.login, id: c.id })
  return { key: `p:${n}`, pr: String(n), title: p.data.title, body: p.data.body ?? '', author: p.data.user.login, merged_at: p.data.merged_at, merge_commit_sha: p.data.merge_commit_sha,
    comments: (await pages(`repos/${SLUG}/issues/${n}/comments`)).map(slim('created_at')), reviews: (await pages(`repos/${SLUG}/pulls/${n}/reviews`)).map(slim('submitted_at')) }
})
console.log(`RESULT commits=${commits.length} commits`)
console.log(`RESULT pulls=${prs.size} pulls`)
console.log(`RESULT api_failures=${failures} reads`)
