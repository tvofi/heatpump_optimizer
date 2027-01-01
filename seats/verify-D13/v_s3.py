"""Verifier harness for D13-s3-01..05 (round 13). Own enumeration and arithmetic over the raw GitHub readings ciwindow.py
cached; imports nothing of the finder's, of governance_cost.py or of dora_keys.py (the job lists are parsed as text).
RUN (audit-r13-D13-s3, after ciwindow.py): python3 -I <this> [cache dir]
Executions: distinct (suite, name, started, completed), conclusion != skipped, duration clipped at 0. PR side: every commit the
pull request lists, each SHA once over the window (so a commit two pull requests list is paid once; the finder's is per merge).
Main side: first-parent commits of the window, push-event suites only."""
import json, re, sys, os, glob, subprocess, collections, datetime as dt, time, statistics as st
C = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/work/d13s3-cache')
S, E = '2026-12-12T14:15:42Z', '2026-12-31T19:15:35Z'; BASE = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
R = lambda k, v: print(f'RESULT {k}={v}')
T = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
J = lambda f: json.load(open(f)); git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True)
pr = {}
for f in glob.glob(f'{C}/*pulls~state-closed*'):
    for p in J(f): pr[p['number']] = p
win = {n: p for n, p in pr.items() if p['merged_at'] and S <= p['merged_at'] <= E}
ev, runs = {}, {}
for f in glob.glob(f'{C}/*actions_runs~*'):
    d = J(f)
    for r in [x for pg in (d if isinstance(d, list) else [d]) for x in (pg or {}).get('workflow_runs', [])]: ev[r['check_suite_id']] = r['event']; runs[r['id']] = r
cr = {}; missing = set(); idx = {m[1]: f for f in os.listdir(C) if (m := re.search(r'commits_([0-9a-f]{40})_check-runs~per_page-100~filter-all', f))}
def ex(sha):
    if sha not in cr:
        fs = [f'{C}/{idx[sha]}'] if sha in idx else []
        if not fs: missing.add(sha); cr[sha] = []
        else: cr[sha] = list({(c['check_suite']['id'], c['name'], c['started_at'], c['completed_at']): c for pg in J(fs[0]) for c in pg['check_runs'] if c['conclusion'] != 'skipped'}.values())
    return cr[sha]
dur = lambda c: max(0, (T(c['completed_at']) - T(c['started_at'])).total_seconds()) if c['started_at'] and c['completed_at'] else 0
bare = lambda n: n.split(' / ', 1)[-1]
src = open('tools/audit/round4/D11/governance_cost.py').read(); GOV = set(re.findall(r'"([\w-]+)"', re.search(r'^GOV = \{(.*?)\}', src, re.M | re.S)[1]))
gs = open('tools/ci/gate.py').read(); MACH = {bare(x) for x in re.findall(r'"([^"]+)"', re.search(r'^MACHINERY_JOBS = \((.*?)\)', gs, re.M | re.S)[1])}
R('merges', len(win)); owner = {}
for n, p in sorted(win.items()):
    f = glob.glob(f'{C}/*_pulls_{n}_commits~*'); shas = [c['sha'] for pg in J(f[0]) for c in pg] if f else []
    for s in [*shas, p['head']['sha']]: owner.setdefault(s, n)
prx = [(owner[s], s, c) for s in owner for c in ex(s)]
fp = [l.split() for l in git('log', '--first-parent', '--format=%H %cI', BASE).stdout.splitlines()]
fpset = {s for s, _ in fp}; mainw = [s for s, t in fp if T(S) <= T(t) <= T(E)]
mx = [(s, c) for s in mainw for c in ex(s) if ev.get(c['check_suite']['id']) == 'push']
R('pr_commits', len(owner)); R('main_commits', len(mainw)); R('commits_without_a_listing', len(missing))
# 01
allx = [c for *_, c in prx] + [c for _, c in mx]; tot = sum(map(dur, allx)); by = collections.Counter()
for c in allx: by[re.sub(r' \(.*', '', bare(c['name']))] += dur(c)
share = lambda names: sum(by[k] for k in names) / tot
R('01_MACH_minus_GOV', sorted(MACH - GOV)); R('01_GOV_minus_MACH', sorted(GOV - MACH))
R('01_share_GOV', round(share(GOV), 3)); R('01_share_GOV_or_MACH', round(share(GOV | MACH), 3)); R('01_share_MACH_only_list', round(share(MACH), 3))
R('01_share_closures', round(share({'closures'}), 3)); R('01_share_arch_instrument', round(share({'arch-instrument'}), 3))
R('01_top_jobs', [(k, round(v / tot, 3)) for k, v in by.most_common(12)])
for d in ('2026-12-12', '2026-12-24'):
    sub = [c for c in allx if (c['started_at'] or '') >= d]; t = sum(map(dur, sub)); g = lambda s: sum(dur(c) for c in sub if bare(c['name']) in s) / t
    R(f'01_since_{d}', f'{g(GOV):.3f}->{g(GOV | MACH):.3f}')
# 02: a main head by its own push run of ci.yml
last = {}
for r in runs.values():
    if r['path'].endswith('/ci.yml') and r['event'] == 'push' and r['head_branch'] == 'main' and S <= r['created_at'] <= E and (r['head_sha'] not in last or r['created_at'] > last[r['head_sha']]['created_at']): last[r['head_sha']] = r
cc = collections.Counter(r['conclusion'] for r in last.values()); R('02_main_ci_runs', dict(cc))
red = lambda s, suite: any(c['conclusion'] == 'failure' for c in ex(s) if c['check_suite']['id'] == suite)
tab = collections.Counter((r['conclusion'], red(s, r['check_suite_id'])) for s, r in last.items()); R('02_conclusion_x_any_red_job', dict(tab))
f = cc['failure']; n = sum(cc.values()); k = f + cc['success']; cr_red = sum(v for (c, rd), v in tab.items() if c == 'cancelled' and rd)
R('02_cfr_over_all_heads', round(f / n, 3)); R('02_cfr_over_concluded', f'{f}/{k}={f/k:.3f}')
R('02_cfr_red_any_over_red_or_success', f"{f+cr_red}/{f+cr_red+cc['success']}={(f+cr_red)/(f+cr_red+cc['success']):.3f}"); R('02_floor_red_over_all', round((f + cr_red) / n, 3))
dd = collections.Counter((r['created_at'][:10], r['conclusion']) for r in last.values()); R('02_cancelled_share_by_day', {d: f"{dd[d,'cancelled']}/{sum(v for (x, _), v in dd.items() if x == d)}" for d in sorted({d for d, _ in dd})})
# 03
inside = [n for n, p in win.items() if p['base']['ref'] == 'main' and p['merge_commit_sha'] not in fpset]
anc = [n for n in inside if git('merge-base', '--is-ancestor', win[n]['merge_commit_sha'], BASE).returncode == 0]
R('03_off_first_parent', sorted(inside)); R('03_of_them_ancestors', len(anc))
mg = sum(dur(c) for _, c in mx if bare(c['name']) in GOV); mt = sum(dur(c) for _, c in mx)
R('03_main_row_recomputed', f'gov {mg/len(win):.0f} gate {(mt-mg)/len(win):.0f} share {mg/mt:.3f}')
wk = collections.Counter((T(win[n]['merged_at']) - T(S)).days // 7 for n in anc); R('03_by_week_of_window', dict(wk))
# 04
pins = [(n, s, c) for n, s, c in prx if bare(c['name']).startswith('mutation-pins')]; oth = [(n, s, c) for n, s, c in prx if not bare(c['name']).startswith('mutation-pins')]
su = lambda L: sum(dur(c) for *_, c in L); cu = lambda L: su([x for x in L if x[2]['conclusion'] == 'cancelled'])
R('04_share_of_pr_seconds', f'{su(pins)/(su(pins)+su(oth)):.3f}'); R('04_per_merge', round(su(pins) / len(win))); R('04_cancelled_share', f'{cu(pins)/su(pins):.3f}'); R('04_control_others', f'{cu(oth)/su(oth):.3f}')
p1 = collections.Counter()
for n, s, c in pins: p1[n] += dur(c)
R('04_prs_running_pins', len(p1)); R('04_top5_prs_share_of_pins', round(sum(v for _, v in p1.most_common(5)) / su(pins), 3)); top = {n for n, _ in p1.most_common(5)}
k5 = [x for x in pins if x[0] not in top]; o5 = [x for x in oth if x[0] not in top]; R('04_without_top5', f'share {su(k5)/(su(k5)+su(o5)):.3f} cancelled {cu(k5)/su(k5):.3f}')
jb = collections.defaultdict(lambda: [0, 0])
for n, s, c in prx: q = jb[re.sub(r' \(.*', '', bare(c['name']))]; q[0] += dur(c); q[1] += dur(c) * (c['conclusion'] == 'cancelled')
R('04_cancelled_share_by_big_job', [(k, round(v[0] / su(prx), 3), round(v[1] / v[0], 3)) for k, v in sorted(jb.items(), key=lambda x: -x[1][0])[:10]])
R('04_cancelled_seconds_share_of_pr', round(cu(pins) / su(prx), 3))
heads = collections.defaultdict(list)
for n, s, c in pins: heads[s].append(c['conclusion'])
R('04_heads', len(heads)); R('04_heads_all_shards_finished', sum('cancelled' not in v for v in heads.values()))
late = [x for x in pins if win[x[0]]['merged_at'] >= '2026-12-24']; R('04_since_12_24_cancelled', f'{cu(late)/max(1,su(late)):.3f} over {len({x[0] for x in late})} PRs')
# 05
def reds(cs):
    l = {}
    for c in cs:
        if c['name'] not in l or (c['started_at'] or '') > (l[c['name']]['started_at'] or ''): l[c['name']] = c
    return {k for k, c in l.items() if c['conclusion'] == 'failure'}
mv = []; g = [0, 0]; flips = collections.Counter(); other = 0
for n, p in win.items():
    cs = ex(p['head']['sha']); a, b = reds(cs), reds([c for c in cs if (c['started_at'] or '9') <= p['merged_at']]); g[0] += 'gate' in a; g[1] += 'gate' in b
    if a != b: mv.append(n); flips.update(a ^ b); other += (a ^ b) != {'gate'}
R('05_moved', f'{len(mv)}/{len(win)}'); R('05_gate_red', g); R('05_names_that_move', flips.most_common(8)); R('05_moved_beyond_gate', other)
# what was 'gate' at the merge instant when red: had any earlier gate at that head succeeded?
ok = 0
for n in mv:
    p = win[n]; cs = [c for c in ex(p['head']['sha']) if c['name'] == 'gate' and (c['started_at'] or '9') <= p['merged_at']]
    ok += any(c['conclusion'] == 'success' for c in cs)
R('05_moved_with_an_earlier_green_gate', ok)
R('load1', f'{os.getloadavg()[0]:.2f}'); R('thread_factor', f'{time.process_time()/time.thread_time():.3f}')
