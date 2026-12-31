// measure.mjs -- audit round 13, seat D13-s1, steps D13.M1 (first-pass yield, rounds) and D13.M2 (coverage by class).
// METRICS, over the merged pull requests whose merge commit is first-parent in v11.0.0..baseline:
//   posted_first_yield  share of pull requests with a parsable posted verdict whose first posted one is `merge`
//   true_first_yield    the same share once verdicts published only on the pull request's own numbered refs
//                       (probe/pre-<N>-*, probe/rev-<N>-*, verdict/<N>, review/<N>; heads or archive tags) join the
//                       walk at their commit time. Key: (head, verdict) pairs no comment of that pull request carries.
//                       Refs named by topic, not number, are not joined, so the gap is a lower bound.
//   double_posts        posted verdicts whose first line and first 400 characters equal the preceding posted one's
//   one_round           pull requests merged on one posted verdict, as `statsHistogram` counts it and with double posts dropped
//   coverage            merges with no parsable posted verdict; exempt = head branch record/* or handoff/selftest-absorb
//                       (dev/programme/RULINGS.md, 2026-12-30, Plan v47 answer 4); Dependabot is not exempt
//   carried             merged pull requests of the window (merge_set.py's API list) that enumerateMerges returns no row for,
//                       because a batch carried them: `/commits/<sha>/pulls` names one pull request per first-parent commit
// HOOKS tools/policy/policy_lint.mjs: enumerateMerges, statsHistogram, waveVerdictRe (production, imported).
// RUN   node dev/audit/rounds/round13/D13/s1/measure.mjs [--perturb hide-ref-block|drop-double-post|reshape|enumerate-carried|publish-blocks]
//   hide-ref-block    one hidden ref block removed           -> true_first_yield numerator +1
//   publish-blocks    every hidden ref block posted as a comment -> hidden_blocks 0, posted yield = true yield
//   drop-double-post  one double post removed                -> double_posts -1, statsHistogram's one-round count +1
//   enumerate-carried one carried pull request handed to enumerateMerges on a row of its own -> carried -1, merges +1
//   reshape           one verdict comment put out of the grammar -> covered -1
//   --enumerate prints the steps' universe, one merged pull request per line; --list names the flipped and uncovered ones
// EXPECT (exact, offline from window.json): see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
// MACHINE linux x86_64, 4 cores; counts only, no timing.
import fs from 'node:fs'
import os from 'node:os'
const L = await import(new URL('../../../../../../tools/policy/policy_lint.mjs', import.meta.url))
const W = JSON.parse(fs.readFileSync(new URL('./window.json', import.meta.url)))
const P = process.argv.includes('--perturb') ? process.argv[process.argv.indexOf('--perturb') + 1] : null
const LIST = process.argv.includes('--list')
const out = (k, v, u = 'count') => console.log(`RESULT ${k}=${v} ${u}`)
const re = L.waveVerdictRe()
const parse = (first) => { const m = re.exec(first); return m ? { ok: Boolean(m[1]), sha: m[2] ?? m[4], cls: m[5] ?? null } : null }
const norm = (at) => new Date(at).toISOString()
const bodyOf = (v) => 'preamble\n'.repeat(v.line - 1) + v.first
const EXEMPT = (p) => /^record\//.test(p.ref) || p.ref === 'handoff/selftest-absorb'

const pulls = new Map(W.commits.filter((c) => c.pulls.length).map((c) => [c.sha, c.pulls[0]]))
const rows = [...W.commits]
if (P === 'enumerate-carried') { rows.push({ sha: 'carried', subject: '' }); pulls.set('carried', W.carried[0].pr); W.prs.push(W.carried[0]) }
const merges = L.enumerateMerges(rows, pulls).prs
const seenPr = new Set(merges.map((m) => m.pr)), carried = W.carried.filter((p) => !seenPr.has(p.pr))
const by = new Map(W.prs.map((p) => [p.pr, p]))
for (const p of W.prs) for (const v of p.verdicts) v.at = norm(v.at)
if (process.argv.includes('--enumerate')) { for (const m of [...merges, ...carried]) console.log(m.pr); process.exit(0) }
const hiddenOf = (p) => {
  const posted = new Set(p.verdicts.filter((v) => v.line === 1 && parse(v.first)).map((v) => { const m = parse(v.first); return m.sha + m.ok }))
  const seen = new Set(), rows = []
  for (const r of W.refs.filter((x) => x.pr === p.pr).map((x) => ({ ...x, at: norm(x.at) })).sort((a, b) => a.at.localeCompare(b.at))) {
    const m = parse(r.first.trim()) ?? (/^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})/.exec(r.first) ? { ok: /merge/.test(r.first.slice(0, 18)), sha: /[0-9a-f]{40}/.exec(r.first)[0] } : null)
    if (!m || posted.has(m.sha + m.ok) || seen.has(m.sha + m.ok) || r.at > norm(p.merged_at)) continue
    seen.add(m.sha + m.ok); rows.push({ ...r, ...m })
  }
  return rows
}
const line = (r) => `Fix review: ${r.ok ? 'merge' : 'blocked'} ${r.sha}${r.ok ? '' : ' other: ref'}`
const isDouble = (v, prev) => prev && v.first === prev.first && v.text === prev.text
const hidden = new Map(merges.map(({ pr }) => [pr, hiddenOf(by.get(pr))]))
const firstOf = (p) => p.verdicts.filter((v) => v.line === 1 && parse(v.first)).sort((a, b) => a.at.localeCompare(b.at))[0]
const flips = () => merges.filter(({ pr }) => { const f = firstOf(by.get(pr)); return f && parse(f.first).ok && hidden.get(pr).some((r) => !r.ok && r.at < f.at) }).map((m) => m.pr)
if (P === 'hide-ref-block') { const pr = flips().find((n) => hidden.get(n).filter((r) => !r.ok).length === 1 && hidden.get(n).length === 1); hidden.set(pr, []) }
if (P === 'publish-blocks') for (const [pr, rows] of hidden) { if (firstOf(by.get(pr))) by.get(pr).verdicts.push(...rows.filter((r) => !r.ok).map((r) => ({ endpoint: 'comments', at: r.at, line: 1, first: line(r), text: r.blob }))); hidden.set(pr, rows.filter((r) => r.ok)) }
if (P === 'drop-double-post') { const p = merges.map((m) => by.get(m.pr)).find((q) => q.verdicts.length === 2 && isDouble(q.verdicts[1], q.verdicts[0])); p.verdicts.pop() }
if (P === 'reshape') { const p = merges.map((m) => by.get(m.pr)).find((q) => q.verdicts.length === 1 && parse(q.verdicts[0].first)); p.verdicts[0].first = `Fix review: PASS -- ${p.verdicts[0].first.slice(12)}` }

const fetchedOf = (pick) => new Map(merges.map(({ pr }) => { const p = by.get(pr), v = pick(p)
  return [pr, { title: p.title, body: '', comments: v.filter((x) => x.endpoint !== 'reviews').map((x) => ({ body: bodyOf(x), created_at: x.at })), reviews: v.filter((x) => x.endpoint === 'reviews').map((x) => ({ body: bodyOf(x), submitted_at: x.at })) }] }))
const classes = ['merge', 'blocked']
const sorted = (p) => [...p.verdicts].sort((a, b) => a.at.localeCompare(b.at))
const posted = L.statsHistogram(merges, fetchedOf((p) => p.verdicts), classes)
const single = L.statsHistogram(merges, fetchedOf((p) => { const v = sorted(p); return v.filter((x, i) => !isDouble(x, v[i - 1])) }), classes)
const joined = L.statsHistogram(merges, fetchedOf((p) => [...p.verdicts, ...(firstOf(p) ? hidden.get(p.pr).map((r) => ({ endpoint: 'comments', at: r.at, line: 1, first: line(r) })) : [])]), classes)

out('api_failures', W.commits.filter((c) => c.error).length)
out('first_parent_commits', W.commits.length)
out('direct_commits_no_pull', W.commits.filter((c) => !c.pulls.length).length)
out('merges', merges.length)
const n = posted.coverage.verdictPrs.size
const entries = (h) => [...h.verdicts.values()].reduce((a, c) => a + c.entries, 0)
const perPr = (h) => { const c = new Map(); for (const [, f] of h) { const k = [...f.comments, ...f.reviews].filter((x) => parse(x.body.trim().split('\n')[0])).length; if (k) c.set(k, (c.get(k) ?? 0) + 1) } return [...c].sort((a, b) => a[0] - b[0]) }
out('covered', n)
out('endpoint_comments', posted.endpoints.get('issue comment')?.entries ?? 0); out('endpoint_reviews', posted.endpoints.get('review')?.entries ?? 0)
out('outside_grammar', posted.unclassified.length)
out('posted_first_yield', `${posted.rounds.firstMerge}/${n}=${(posted.rounds.firstMerge / n).toFixed(3)}`, 'share')
const dist = perPr(fetchedOf((p) => p.verdicts))
out('rounds_mean', (entries(posted) / n).toFixed(3), 'verdicts/merge'); out('rounds_max', Math.max(...dist.map((d) => d[0])), 'verdicts')
out('rounds_distribution', dist.map((d) => d.join('x')).join(','), 'verdicts x merges')
out('one_round_posted', `${posted.rounds.oneRound}/${n}=${(posted.rounds.oneRound / n).toFixed(3)}`, 'share')
out('repeat_entries', posted.rounds.repeat.entries); out('reverify_entries', posted.rounds.reverify.entries); out('repair_entries', posted.rounds.repair.entries)
out('double_posts', entries(posted) - entries(single)); out('double_post_prs', merges.filter(({ pr }) => { const v = sorted(by.get(pr)); return v.some((x, i) => isDouble(x, v[i - 1])) }).length)
out('one_round_single', `${single.rounds.oneRound}/${n}=${(single.rounds.oneRound / n).toFixed(3)}`, 'share')
out('rounds_mean_single', (entries(single) / n).toFixed(3), 'verdicts/merge')
const fl = flips(), hb = [...hidden].filter(([pr]) => firstOf(by.get(pr)))
out('prs_with_numbered_ref_verdict', merges.filter(({ pr }) => W.refs.some((r) => r.pr === pr)).length)
out('hidden_blocks', hb.reduce((a, [, r]) => a + r.filter((x) => !x.ok).length, 0)); out('hidden_merges', hb.reduce((a, [, r]) => a + r.filter((x) => x.ok).length, 0))
out('posted_blocks', entries(posted) - (posted.verdicts.get('merge')?.entries ?? 0))
out('flipped_prs', fl.length)
out('true_first_yield', `${joined.rounds.firstMerge}/${n}=${(joined.rounds.firstMerge / n).toFixed(3)}`, 'share')
out('rounds_mean_joined', (entries(joined) / n).toFixed(3), 'verdicts/merge')
const days = [...new Set(merges.map(({ pr }) => by.get(pr).merged_at.slice(0, 10)))]
const gap = days.map((d) => { const s = merges.filter(({ pr }) => by.get(pr).merged_at.slice(0, 10) === d && firstOf(by.get(pr))); return [d, fl.filter((x) => s.some((m) => m.pr === x)).length, s.length] }).filter((g) => g[2])
const sh = gap.map((g) => g[1] / g[2]), top = [...gap].sort((a, b) => b[1] - a[1])[0]
out('flip_share_by_day', `${gap.length}days,min=${Math.min(...sh).toFixed(3)},max=${Math.max(...sh).toFixed(3)}`, 'share')
out('flip_share_without_top_day', `${fl.length - top[1]}/${n - top[2]}=${((fl.length - top[1]) / (n - top[2])).toFixed(3)}`, `share(dropped ${top[0]})`)
const none = posted.coverage.noVerdict.map((x) => by.get(x)), ex = none.filter(EXEMPT), not = none.filter((p) => !EXEMPT(p))
out('no_verdict', none.length); out('no_verdict_exempt', ex.length); out('no_verdict_not_exempt', not.length)
out('exempt_branch_merges', merges.filter(({ pr }) => EXEMPT(by.get(pr))).length)
for (const [k, c] of [...posted.coverage.byClass].sort()) out(`class_${k.replace(/\W/g, '')}`, `${c.noVerdict.length}/${c.window.length},exempt=${c.noVerdict.filter((x) => EXEMPT(by.get(x))).length}`, 'none/window')
const au = {}; for (const { pr } of merges) { const p = by.get(pr), a = (au[p.author] ??= [0, 0]); a[1]++; if (none.includes(p)) a[0]++ }
for (const [k, a] of Object.entries(au)) out(`author_${k}`, a.join('/'), 'none/window')
out('last_verdict_not_at_merged_head', merges.filter(({ pr }) => { const v = sorted(by.get(pr)).filter((x) => x.line === 1 && parse(x.first)).at(-1); return v && parse(v.first).sha !== by.get(pr).head }).length)
if (LIST) {
  console.log('flipped', fl.map((pr) => `#${pr}:${hidden.get(pr).filter((r) => !r.ok && r.at < firstOf(by.get(pr)).at).map((r) => r.sha.slice(0, 8) + '@' + r.ref.replace(/^tags\/archive\//, '')).join('+')}`).join('\n  '))
  console.log('not exempt', not.map((p) => `#${p.pr} ${p.author} ${p.ref} refs=${W.refs.filter((r) => r.pr === p.pr).map((r) => r.first.slice(12, 27)).join('|') || '-'} approvals=${p.approvals.join(',')}`).join('\n  '))
}
const cv = carried.map((p) => p.verdicts.filter((v) => v.line === 1 && parse(v.first)).sort((a, b) => a.at.localeCompare(b.at)).map((v) => parse(v.first)))
const cn = cv.filter((v) => v.length), shas = new Set(W.commits.map((x) => x.sha))
out('carried', carried.length); out('carried_merge_commit_first_parent', carried.filter((p) => shas.has(p.merge_commit_sha)).length)
out('carried_no_verdict', carried.length - cn.length); out('carried_verdicts', cn.flat().length); out('carried_last_blocked', cn.filter((v) => !v.at(-1).ok).length)
out('all_merges', merges.length + carried.length); out('all_no_verdict_not_exempt', not.length + carried.filter((p, i) => !cv[i].length && !EXEMPT(p)).length)
out('all_posted_first_yield', `${posted.rounds.firstMerge + cn.filter((v) => v[0].ok).length}/${n + cn.length}=${((posted.rounds.firstMerge + cn.filter((v) => v[0].ok).length) / (n + cn.length)).toFixed(3)}`, 'share')
const ns = (t) => Number(fs.readFileSync(`/proc/self/task/${t}/schedstat`, 'utf8').split(' ')[0])
const tasks = fs.readdirSync('/proc/self/task'), all = tasks.reduce((a, t) => a + ns(t), 0)
out('thread_factor', (all / ns(process.pid)).toFixed(2), 'process_cpu/main_thread_cpu (node GC and JIT threads; counts only, no timing rests on it)'); out('load1', os.loadavg()[0].toFixed(2), 'load'); out('swapins', (fs.readFileSync('/proc/vmstat', 'utf8').match(/^pswpin (\d+)/m) ?? [0, 0])[1])
