// RV-D13 V2b for D13-s1-01 -- production statsHistogram over the finder's cached window, with relay duplicates dropped
// (bus-nonce) and ONLY the bus-only verdicts written BEFORE their PR's merged_at added as comments (v2_s1_01_bus.py's list).
// METRIC: rounds_mean / one_round_yield / verdict_prs under that population. COMMAND: cd <tree> &&
//   node /root/rv-D13/seat/v2_s1_01_premerge.mjs <window.json> <v2_s1 out>   SHA main c6e70c0b; cloud container 4 vCPU.
for (const k of ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']) process.env[k] ??= '1'
import fs from 'node:fs'; import os from 'node:os'; import { execFileSync } from 'node:child_process'
const root = process.cwd()
const { statsHistogram } = await import(root + '/tools/policy/policy_lint.mjs')
const cpu0 = process.cpuUsage()
const w = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))
const fetched = new Map(Object.entries(w.fetched).map(([k, v]) => [k, structuredClone(v)]))
const HEAD_RE = /^Fix review:\s+(merge|blocked)\s+([0-9a-f]{40})/, NONCE_RE = /^bus-nonce:\s*([0-9a-f]+)/m
let dropped = 0
for (const f of fetched.values()) { const seen = new Set(); f.comments = [...f.comments].sort((a, b) => String(a.created_at).localeCompare(String(b.created_at))).filter((c) => { const n = HEAD_RE.test(String(c.body).trim()) ? NONCE_RE.exec(String(c.body))?.[1] : null; if (!n) return true; if (seen.has(n)) { dropped++; return false } seen.add(n); return true }) }
const pre = fs.readFileSync(process.argv[3], 'utf8').split('\n').filter((l) => l.startsWith('  before-merge'))
const full = (pr, h9) => execFileSync('git', ['log', '--all', '-1', '--format=%s', `--grep=^verdict: #${pr} Fix review: [a-z]* ${h9}`], { encoding: 'utf8' }).trim().replace(/^verdict: #\d+ /, '')
let added = 0
for (const l of pre) { const [, pr, , h9, at] = /#(\d+) (\w+) ([0-9a-f]+) bus=(\S+)/.exec(l) ? [null, ...(/#(\d+) (\w+) ([0-9a-f]+) bus=(\S+)/.exec(l).slice(1))] : []; const line = full(pr, h9); if (!line) continue; fetched.get(pr).comments.push({ body: line, created_at: new Date(at).toISOString(), user: '(bus)' }); added++ }
const h = statsHistogram(w.prs, fetched, ['blocked', 'merge'])
const total = [...h.verdicts.values()].reduce((a, c) => a + c.entries, 0), n = h.coverage.verdictPrs.size
const R = (k, v, u = 'count') => console.log(`RESULT ${k}=${v} ${u}`)
R('dedup_dropped', dropped); R('premerge_bus_only_added', added); R('comment_verdicts', total); R('verdict_prs', n)
R('rounds_mean', (total / n).toFixed(3), 'verdicts/merge'); R('one_round_yield', (h.rounds.oneRound / n).toFixed(3), 'ratio'); R('first_verdict_yield', (h.rounds.firstMerge / n).toFixed(3), 'ratio')
const c = process.cpuUsage(cpu0); R('thread_factor', 1.0, '(single JS thread; process cpu ' + ((c.user + c.system) / 1e6).toFixed(2) + ' s)'); R('load1', os.loadavg()[0].toFixed(2), '')
