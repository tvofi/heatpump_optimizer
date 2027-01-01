// fetch.mjs -- round 13 D13-s1: snapshot of the window's merges and verdict-bearing records.
// Enumerates first-parent commits FROM..TO, asks /commits/<sha>/pulls for each, then drives the
// production `fetchWindow` over the merged pull requests. Shards run at once (6) as child processes.
// Run: GITHUB_TOKEN=... node dev/audit/rounds/round13/D13/s1/fetch.mjs raw.json
// Shard mode (internal): node fetch.mjs --shard commits|prs < json
import { execFileSync, spawn } from 'node:child_process'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
const SELF = fileURLToPath(import.meta.url)
const { fetchWindow } = await import(new URL('../../../../../../tools/policy/policy_lint.mjs', import.meta.url))
const FROM = 'v11.0.0', TO = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894', N = 6
const SLUG = 'tvofi/heatpump_optimizer'
const get = (p) => {
  for (let k = 0; ; k++) {
    try {
      return JSON.parse(execFileSync('curl', ['-sS', '--fail', '-K', '-', 'https://api.github.com' + p],
        { input: `header = "Authorization: Bearer ${process.env.GITHUB_TOKEN}"\n`, encoding: 'utf8', maxBuffer: 1 << 26 }))
    } catch (e) { if (k >= 2) return { error: String(e.message).slice(0, 160) } }
  }
}
if (process.argv[2] === '--shard') {
  const items = JSON.parse(fs.readFileSync(0, 'utf8'))
  let out
  if (process.argv[3] === 'commits') {
    out = items.map((c) => { const r = get(`/repos/${SLUG}/commits/${c.sha}/pulls`)
      return { ...c, error: r.error, pulls: Array.isArray(r) ? r.map((p) => ({ number: p.number, merge_commit_sha: p.merge_commit_sha, merged_at: p.merged_at })) : null } })
  } else {
    out = items.map((pr) => { const w = fetchWindow([{ pr }]); const p = get(`/repos/${SLUG}/pulls/${pr}`)
      return { pr, fetchError: w.fetchError, ...(w.fetched.get(pr) ?? {}), author: p.user?.login, ref: p.head?.ref, head: p.head?.sha,
        merged_at: p.merged_at, created_at: p.created_at, merge_commit_sha: p.merge_commit_sha, nComments: p.comments, changed_files: p.changed_files } })
  }
  await new Promise((r) => process.stdout.write(JSON.stringify(out), r)); process.exit(0)
}
const shard = (kind, items) => Promise.all(Array.from({ length: N }, (_, i) => new Promise((ok, no) => {
  const c = spawn('node', [SELF, '--shard', kind], { stdio: ['pipe', 'pipe', 'inherit'] }); let o = ''
  c.stdout.setEncoding('utf8')
  c.stdout.on('data', (d) => { o += d }); c.on('close', (rc) => (rc ? no(new Error(`shard rc ${rc}`)) : ok(JSON.parse(o))))
  c.stdin.end(JSON.stringify(items.filter((_, j) => j % N === i)))
}))).then((a) => a.flat())
const commits = execFileSync('git', ['log', '--first-parent', '--format=%H%x09%cI%x09%s', `${FROM}..${TO}`], { encoding: 'utf8' }).trim().split('\n')
  .map((l) => { const [sha, date, ...s] = l.split('\t'); return { sha, date, subject: s.join('\t') } })
const c = await shard('commits', commits)
const order = new Map(commits.map((x, i) => [x.sha, i])); c.sort((a, b) => order.get(a.sha) - order.get(b.sha))
const prs = [...new Set(c.flatMap((x) => (x.pulls ?? []).map((p) => String(p.number))))]
console.log(`commits ${c.length} commit_failures ${c.filter((x) => x.error).length} prs ${prs.length}`)
const p = await shard('prs', prs)
console.log(`pr_failures ${p.filter((x) => x.fetchError || !x.merged_at).length}`)
fs.writeFileSync(process.argv[2], JSON.stringify({ from: FROM, to: TO, commits: c, prs: p }))
