// V2 independent harness for D13-k1-1..5. Run from the baseline clone root:
//   node <this> <mode>    modes: k1 k2 k5 k4 k3
// Extracts the named production functions verbatim from tools/policy/policy_lint.mjs
// and drives them with fixtures built here (git log of this clone; live gh api where noted).
import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
const SRC = fs.readFileSync('tools/policy/policy_lint.mjs', 'utf8')
const fn = (name) => { const i = SRC.search(new RegExp(`^(export )?function ${name}\\(`, 'm')); if (i < 0) throw name
  const s = SRC.slice(i).replace(/^export /, ''); const end = s.search(/\n}\n/); return s.slice(0, end + 3) }
const cst = (name) => SRC.match(new RegExp(`^const ${name} = .*$`, 'm'))[0]
const load = (names, consts, extra = '') => new Function('execFileSync', 'process', `${consts.map(cst).join('\n')}\n${extra}\n${names.map(fn).join('\n')}\nreturn {${names.join(',')}}`)(execFileSync, process)
const git = (a) => execFileSync('git', a, { encoding: 'utf8', maxBuffer: 1 << 28 })
const SINCE = '92d38ecb640bd462f2e19c0814d0f0b7df1ee692'
const commits = git(['log', '--first-parent', '--format=%H%x09%P%x09%s', `${SINCE}..HEAD`]).trim().split('\n').map((l) => { const [sha, p, subject] = l.split('\t'); return { sha, parents: p.split(' ').length, subject } })
const mode = process.argv[2]
if (mode === 'k1') {
  const F = load(['resolvePrFromCommit', 'confirmGapMerge', 'fetchPullsBySha'], ['MERGE_SUBJECT_RE', 'MERGE_COMMIT_SUBJECT_RE'])
  // Own enumerator over git: single-parent first-parent commits whose subject ends (#N).
  const singles = commits.filter((c) => c.parents === 1); const hits = singles.filter((c) => /\(#\d+\)\s*$/.test(c.subject))
  console.log(`MINE first_parent=${commits.length} single_parent=${singles.length} single_parent_trailing_pr=${hits.length} ${hits.map((c) => c.sha.slice(0, 7)).join(',')}`)
  // Minimal fixture: [real merge A (api row), the stamp (api []), real merge B]. /pulls/4291 answers the live merge_commit_sha.
  const stamp = commits.find((c) => c.sha.startsWith('62a4f29')); const merges = commits.filter((c) => c.parents === 2)
  const fx = [merges[0], stamp, merges[1]]; const calls = []
  const get = (p) => { calls.push(p); let m
    if ((m = p.match(/commits\/([0-9a-f]{40})\/pulls$/))) return { ok: true, data: m[1] === stamp.sha ? [] : [{ number: 1000 + calls.length, merge_commit_sha: m[1] }] }
    if (p.endsWith('/pulls/4291')) return { ok: true, data: { number: 4291, merge_commit_sha: process.env.LIVE_4291 } }
    return { ok: false, why: 'HTTP 404' } }
  const r = F.fetchPullsBySha(fx, get, 'o/r')
  console.log(`RESULT_FIXTURE ok=${r.ok} mapped=${r.map ? r.map.size : 0} calls=${calls.length} why=${(r.why || '').slice(0, 90)}`)
  const r2 = F.fetchPullsBySha([merges[0], merges[1]], get, 'o/r')
  console.log(`NULL_FIXTURE(stamp removed) ok=${r2.ok} mapped=${r2.map.size}`)
  if (process.env.LIVE === '1') { // real ghGet, real API, production function, this window
    const G = load(['ghGet', 'resolvePrFromCommit', 'confirmGapMerge', 'fetchPullsBySha'], ['MERGE_SUBJECT_RE', 'MERGE_COMMIT_SUBJECT_RE'])
    let n = 0; const counting = (p) => { n += 1; return G.ghGet(p) }
    const live = G.fetchPullsBySha(commits, counting, 'tvofi/heatpump_optimizer')
    console.log(`RESULT_LIVE ok=${live.ok} reads=${n} why=${(live.why || '').slice(0, 120)}`)
  }
}
if (mode === 'k5') {
  const F = load(['enumerateMerges'], ['MERGE_SUBJECT_RE', 'MERGE_COMMIT_SUBJECT_RE'])
  const r = F.enumerateMerges(commits, null)
  const mergeSubj = commits.filter((c) => /^Merge pull request #\d+\b/.test(c.subject)).length
  console.log(`RESULT subject_mode_count=${r.prs.length} prs=${r.prs.map((p) => p.pr + '@' + p.sha.slice(0, 7)).join(',')} merge_pull_request_subjects=${mergeSubj} two_parent=${commits.filter((c) => c.parents === 2).length}`)
}
if (mode === 'k2') {
  // Production ghGet + exported fetchWindow driven through my own fake curl (bin/curl), which answers 502 for FAILPATH.
  const G = load(['ghGet'], [])
  process.env.GITHUB_TOKEN = 'x'
  const a = G.ghGet('/repos/o/r/pulls/1'); process.env.FAILPATH = '/pulls/1'; const b = G.ghGet('/repos/o/r/pulls/1'); delete process.env.FAILPATH
  console.log(`RESULT ghGet_200 ok=${a.ok}; ghGet_502 ok=${b.ok} why=${b.why}; curl_invocations=${fs.readFileSync(process.env.LEDGER, 'utf8').trim().split('\n').length} (one per call: no retry)`)
  const { fetchWindow } = await import(process.cwd() + '/tools/policy/policy_lint.mjs')
  const prs = Array.from({ length: 50 }, (_, i) => ({ pr: String(i + 1) }))
  fs.writeFileSync(process.env.LEDGER, '')
  const ok = fetchWindow(prs); process.env.FAILPATH = '/pulls/37/reviews'; const bad = fetchWindow(prs)
  console.log(`RESULT fetchWindow_clean fetched=${ok.fetched.size} err=${ok.fetchError}; one_502_at_pr37 fetched=${bad.fetched.size} err=${bad.fetchError}`)
}
if (mode === 'k4') {
  const F = load(['prClass'], [])
  // Titles from the merge commits' own bodies (GitHub writes the PR title as the body's first line), not from the API.
  const rows = git(['log', '--first-parent', '--merges', '--format=%s%x1f%b%x1e', `${SINCE}..HEAD`]).split('\x1e').map((x) => x.trim()).filter(Boolean)
  const cls = {}; let grp = 0; let untypedGrp = 0; const authors = {}
  for (const r of rows) { const [s, b] = r.split('\x1f'); const t = (b || '').split('\n')[0].trim(); const k = F.prClass({ title: t }); cls[k] = (cls[k] || 0) + 1
    if (/^R\d+-[A-Z0-9]/.test(t)) { grp += 1; if (k === '(untyped)') untypedGrp += 1 } }
  console.log(`RESULT merge_commits=${rows.length} untyped=${cls['(untyped)']} group_id_titles=${grp} group_id_untyped=${untypedGrp} classes=${JSON.stringify(cls)}`)
}
if (mode === 'k3') {
  // Live: comments + reviews of the 15 PRs, driven through the production exported statsHistogram/statsCoverageLine.
  const L = await import(process.cwd() + '/tools/policy/policy_lint.mjs')
  const nums = process.argv.slice(3); const fetched = new Map(); let firstLine = 0; let embedded = 0
  const gh = (p) => JSON.parse(execFileSync('gh', ['api', p], { encoding: 'utf8', maxBuffer: 1 << 26 }))
  for (const n of nums) { const pr = gh(`repos/tvofi/heatpump_optimizer/pulls/${n}`); const c = gh(`repos/tvofi/heatpump_optimizer/issues/${n}/comments?per_page=100`); const r = gh(`repos/tvofi/heatpump_optimizer/pulls/${n}/reviews?per_page=100`)
    const all = [...c, ...r]; if (all.some((x) => /^Fix review:\s*(merge|blocked)/.test(String(x.body ?? '').trim().split('\n')[0]))) firstLine += 1
    if (all.some((x) => String(x.body ?? '').trim().split('\n').slice(1).some((l) => /^Fix review:\s*(merge|blocked)/.test(l.trim())))) embedded += 1
    fetched.set(n, { body: pr.body ?? '', title: pr.title ?? '', comments: c, reviews: r }) }
  const h = L.statsHistogram(nums.map((pr) => ({ pr })), fetched, ['merge', 'blocked'])
  console.log(`RESULT live_prs=${nums.length} with_first_line_verdict=${firstLine} with_embedded_verdict_line=${embedded} instrument_verdictPrs=${h.coverage.verdictPrs.size} noVerdict=${h.coverage.noVerdict.length} outside_grammar_reported=${h.unclassified.length}`)
  console.log(L.statsCoverageLine(h.coverage).slice(0, 200))
}
