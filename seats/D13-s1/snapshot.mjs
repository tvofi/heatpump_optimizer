// snapshot.mjs -- reduce fetch.mjs's raw.json and refs.py's vfiles.json to window.json, the committed
// population measure.mjs reads: first lines, times, endpoints and a digest of the text, never the text.
// Run: node dev/audit/rounds/round13/D13/s1/snapshot.mjs raw.json vfiles.json inner.json
// inner.json: fetch.mjs --shard prs over the numbers merge_set.py prints as only_api (merged pull requests no first-parent commit names).
import fs from 'node:fs'
import crypto from 'node:crypto'
const R = JSON.parse(fs.readFileSync(process.argv[2])), V = JSON.parse(fs.readFileSync(process.argv[3]))
const FR = /^Fix review:/i
const row = (body, at, endpoint, who) => {
  const lines = String(body ?? '').trim().split('\n'), i = lines.findIndex((l) => FR.test(l))
  if (i < 0) return null
  const text = lines.slice(i + 1).join('\n').trim().slice(0, 400)
  return { endpoint, at, who, line: i + 1, first: lines[i].slice(0, 200), text: crypto.createHash('sha256').update(text).digest('hex').slice(0, 16), nonce: /^bus-nonce: (\w+)/m.exec(body)?.[1] ?? null }
}
const I = JSON.parse(fs.readFileSync(process.argv[4]))
const reduce = (p) => ({ pr: p.pr, title: p.title, author: p.author, ref: p.ref, head: p.head, merged_at: p.merged_at,
  approvals: p.reviews.filter((r) => r.state === 'APPROVED').map((r) => r.user?.login),
  verdicts: [...p.comments.map((c) => row(c.body, c.created_at, 'comments', c.user?.login)), ...p.reviews.map((r) => row(r.body, r.submitted_at, 'reviews', r.user?.login))].filter(Boolean), merge_commit_sha: p.merge_commit_sha })
const prs = R.prs.map(reduce), carried = I.map(reduce)
const refs = V.filter((v) => v.verdict).map((v) => ({ pr: v.pr, ref: v.ref, at: v.date.replace('+00:00', 'Z'), first: v.first, blob: v.blob }))
const commits = R.commits.map((c) => ({ sha: c.sha, date: c.date, subject: c.subject, error: c.error, pulls: (c.pulls ?? []).map((p) => String(p.number)) }))
fs.writeFileSync(new URL('./window.json', import.meta.url), JSON.stringify({ from: R.from, to: R.to, commits, prs, carried, refs }, null, 0).replace(/\},\{/g, '},\n{') + '\n')
