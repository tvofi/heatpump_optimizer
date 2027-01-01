#!/usr/bin/env python3
"""roster_lint.py: which live rosters the `tests / briefs` job lints, and what it says of one that breaks a rule.

METRIC: linted = tracked dev/programme/rosters/wave-*-groups.json files that the job's own command, `node
  tools/policy/brief_lint.mjs`, prints a report section for. Key: the delivered report heading, not the file glob.
RUN: python3 dev/audit/rounds/round13/D11/s3/roster_lint.py [--ref REV] [--perturb]   (a scratch clone under $TMPDIR)
INSTRUMENTED: tools/policy/brief_lint.mjs:main (its no-argument roster list). Node 22, git, no network.
DRIVE: one live group of wave-r13-groups.json is given `after: ["NO-SUCH-GROUP"]`, which brief_lint.mjs:742 refuses.
NULL CONTROL: the same file named on the command line is refused (rc 1, the planted error printed).
PERTURBATION (--perturb): main's default list also reads ROSTERS_DIR: linted goes 0 -> 5, the default rc 0 -> 1.
EXPECTED at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: linted 0 of 5, planted_default_rc 0, planted_named_rc 1; exact.
"""
import concurrent.futures as cf, json, os, re, subprocess, sys, tempfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 6)); A = sys.argv
ref = A[A.index('--ref') + 1] if '--ref' in A else '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
d = tempfile.mkdtemp(); env = {k: v for k, v in os.environ.items() if not re.search('TOKEN', k)}
def sh(*a, cwd=None): return subprocess.run(a, cwd=cwd, capture_output=True, text=True, env=env)
def clone(n):
    c = os.path.join(d, n); r = sh('git', 'clone', '-q', '--shared', '--no-checkout', R, c); assert not r.returncode, r.stderr
    assert not sh('git', 'checkout', '-q', '-B', 'main', ref, cwd=c).returncode
    if '--perturb' in A:
        p = c + '/tools/policy/brief_lint.mjs'; s = open(p).read(); a = '    ? workflowFiles(ROSTER_FILE_RE)\n'; assert a in s
        open(p, 'w').write(s.replace(a, '    ? [...workflowFiles(ROSTER_FILE_RE), ...fs.readdirSync(ROSTERS_DIR).filter((f) => ROSTER_FILE_RE.test(f)).map((f) => path.join(ROSTERS_DIR, f))]\n'))
    return c
clean, bad = clone('clean'), clone('bad')
P = 'dev/programme/rosters/wave-r13-groups.json'
j = json.load(open(f'{bad}/{P}')); g = next(g for g in j['groups'] if g['resume']['stage'] == 'not-started'); g['after'] = ['NO-SUCH-GROUP']
open(f'{bad}/{P}', 'w').write(json.dumps(j, indent=1, ensure_ascii=False) + '\n')
live = [f for f in sh('git', 'ls-files', 'dev/programme/rosters', cwd=clean).stdout.split() if re.search(r'/wave-.*-groups\.json$', f)]
run = lambda c, *a: sh('node', 'tools/policy/brief_lint.mjs', *a, cwd=c)
with cf.ThreadPoolExecutor(4) as x:
    f0, f1, f2, f3 = x.submit(run, clean), x.submit(run, bad), x.submit(run, bad, P), x.submit(run, clean, *live)
r0, r1, r2, r3 = (f.result() for f in (f0, f1, f2, f3))
heads = set(re.findall(r'^== (.+) ==$', r0.stdout, re.M)); err = lambda r: 'NO-SUCH-GROUP' in r.stdout
groups = sum(len(json.load(open(f'{clean}/{f}'))['groups']) for f in live)
print('live rosters:', live, 'groups', groups); print('wave files the job reports on:', sorted(h for h in heads if 'wave-' in h))
print('named run over the live rosters, clean tree:', re.findall(r'TOTAL: .*', r3.stdout)); print([l for l in r3.stdout.split('\n') if 'ERROR' in l][:6])
for k, v in dict(live_rosters=len(live), linted=sum(f in heads for f in live), clean_default_rc=r0.returncode, planted_default_rc=r1.returncode, planted_named_rc=r2.returncode).items(): print(f'RESULT {k}={v} count')
print('planted error printed by default / by name:', err(r1), err(r2))
print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
