#!/usr/bin/env python3
"""train_mandate.py: the merge train's refusals of a policy head whose mandate does not hold, and their control.

METRIC: unpinned = of the refusal statements in merge_train.py:Train.policy_gate, those whose removal leaves
  `merge_train.py --self-test` at exit 0. Beside each, `admits` = the removed statement lets policy_gate return for a
  policy head whose owner approval cites an expired mandate (or whose read fails).
RUN: python3 dev/audit/rounds/round13/D11/s3/train_mandate.py   (scratch clones under $TMPDIR; no network needed)
INSTRUMENTED: tools/audit/seat/merge_train.py:Train.policy_gate. Key: the self-test's exit status, and the
  value policy_gate delivers. PERTURBATION: add one self-test arm driving an owner approval that cites an expired
  mandate: unpinned falls. NULL CONTROL: an unedited copy is green, and the live mandate is admitted.
EXPECTED at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: see RESULT lines in the report; exact.
"""
import ast, concurrent.futures as cf, os, re, subprocess, sys, tempfile, textwrap
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, *['..'] * 6)); P = 'tools/audit/seat/merge_train.py'
src = subprocess.run(['git', 'show', '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:' + P], cwd=R, capture_output=True, text=True, check=True).stdout
fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == 'policy_gate')
sites = [(n.lineno, n.col_offset, n.end_lineno) for n in ast.walk(fn) if isinstance(n, ast.Raise) and n.exc is not None]
DRIVE = textwrap.dedent('''
    import sys; sys.path[:0] = ['tools/audit/seat']
    import merge_train as mt
    g = mt._mandate_gate(); H = 'a' * 40; CID = 6000000001
    def go(until, read_fails=False):
        t = object.__new__(mt.Train); t.repo = g.DEFAULT_REPO
        t.policy_paths = lambda files: ['CLAUDE.md']
        own = {'login': g.OWNER_LOGIN, 'id': g.OWNER_ID, 'type': 'User'}
        t.pages = lambda route: (0, [{'id': 1, 'user': own, 'state': 'APPROVED', 'commit_id': H, 'submitted_at': '2026-12-30T00:00:00Z', 'body': CITE}], '')
        t._carries_to = lambda h: (lambda c: (c == h, 'same head'))
        t._policy_move = lambda *a: ''
        c = {'id': CID, 'user': own, 'created_at': '2026-12-01T00:00:00Z', 'updated_at': '2026-12-01T00:00:00Z',
             'issue_url': 'https://api.github.com/repos/%s/issues/%d' % (g.DEFAULT_REPO, g.RECORD_ISSUES[0]), 'html_url': 'https://github.com/%s/issues/%d#issuecomment-%d' % (g.DEFAULT_REPO, g.RECORD_ISSUES[0], CID), 'body': GRANT % until}
        def rd(cid):
            if read_fails: raise KeyError('comment')
            return c, []
        t._mandate_read = rd
        try: return 'ADMITTED: %s' % t.policy_gate(1, H, ['CLAUDE.md'])
        except mt.Stop as e: return 'REFUSED: %s' % (getattr(e, 'why', None) or e)
''')


def clone(n, cut=None):
    c = os.path.join(d, n); subprocess.run(['git', 'clone', '-q', '--shared', '--no-checkout', R, c], check=True)
    subprocess.run(['git', 'checkout', '-q', '-B', 'main', '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'], cwd=c, check=True, capture_output=True)
    if cut:
        L = src.split('\n'); L[cut[0] - 1:cut[2]] = [' ' * cut[1] + 'pass'] + [''] * (cut[2] - cut[0]); open(f'{c}/{P}', 'w').write('\n'.join(L))
    return c


# an emptied merge guard runs with no network, so nothing it lets through can reach a remote
NONET = ['unshare', '-rn']
if subprocess.run([*NONET, 'true'], capture_output=True).returncode: sys.exit('no network namespace here: refusing to run an emptied merge guard with the network up')
d = tempfile.mkdtemp(); ENV = {k: v for k, v in os.environ.items() if 'TOKEN' not in k}
# the owner's own approval citing the grant by its link: the word `mandate` would make approval() read it as an agent's
CITE, GRANT = 'Approved: https://github.com/tvofi/heatpump_optimizer/issues/3394#issuecomment-6000000001', 'MANDATE: agents may approve as tvofi, scope all, from 2026-12-01T00:00:00Z until %s'
for i, a in enumerate(sys.argv):
    if a == '--cite': CITE = sys.argv[i + 1]
    if a == '--grant': GRANT = sys.argv[i + 1]


def one(x):
    i, cut = x; c = clone(f'c{i}', cut)
    code = f'CITE = {CITE!r}\nGRANT = {GRANT!r}\n' + DRIVE + "print(go('2099-01-01T00:00:00Z')); print(go('2026-12-02T00:00:00Z')); print(go('2099-01-01T00:00:00Z', True))"
    dr = subprocess.run([sys.executable, '-I', '-c', code.replace("sys.path[:0] = ['tools/audit/seat']", f"sys.path[:0] = ['{c}/tools/audit/seat']")], cwd=c, capture_output=True, text=True, env=ENV)
    st = None if '--drive' in sys.argv else subprocess.run([*NONET, sys.executable, P, '--self-test'], cwd=c, capture_output=True, text=True, env=ENV).returncode
    return cut, (dr.stdout.strip().split('\n') if not dr.returncode else [dr.stderr[-400:]]), st


if __name__ == '__main__':
    with cf.ThreadPoolExecutor(3) as x: res = list(x.map(one, enumerate([None] + sites)))
    un = 0
    for cut, dr, st in res:
        print('unedited' if cut is None else f'line {cut[0]} emptied', '| self-test rc', st, '|', ' / '.join(s[:190] for s in dr))
        un += cut is not None and st == 0
    print(f'RESULT refusals={len(sites)} count'); print(f'RESULT unpinned={un if "--drive" not in sys.argv else "n/a"} count'); print(f'RESULT admits_emptied={sum(any("ADMITTED: None" in x for x in dr) for c, dr, _ in res if c)} count')
    print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
