import sys, json, datetime as dt, subprocess, copy
from collections import Counter
sys.path.insert(0, 'tools/plan'); sys.path.insert(0, 'tools/audit/seat')
import replan as R
RL = R.roster_lib; PW=('2026-11-21T00:00:00Z','2026-11-30T00:00:00Z')
D = json.load(open('tools/plan/durations.json'))
def git(*a): return subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout.strip()
def at_ref(r, when): return git('rev-list', '-1', f'--before={when}', 'origin/main', '--', f'dev/programme/rosters/wave-r{r}-groups.json')
def roster(r, sha): return json.loads(git('show', f'{sha}:dev/programme/rosters/wave-r{r}-groups.json'))
def run(r, t0, tag, whens, reset0):
    fx = copy.deepcopy(D['closing']['13'])
    z = R._utc(t0)
    fx['pace'] = {'round': r - 1, 'from': PW[0], 'to': PW[1]}
    dur = {**D, 'closing': {str(r): fx}}
    first = roster(r, git('rev-list', '--reverse', 'origin/main', '--', f'dev/programme/rosters/wave-r{r}-groups.json').split()[0])
    base = roster(r, at_ref(r, R.iso(z + dt.timedelta(hours=24), 0)) or '') 
    R.read_approved = lambda repo, n: {'p50': '2026-01-01', 'p80': '2026-01-01', 'start': R.iso(z, 0), 'groups': sorted(R.groups_of(base)), 'source': 'bt'}
    for w in whens:
        sha = at_ref(r, w); ro = roster(r, sha); start = R._utc(w)
        legacy = RL.read_legacy('.', f'dev/programme/rosters/wave-r{r}-groups.json')
        st = Counter(g['resume']['stage'] for g in R.groups_of(ro).values())
        for label, used in (('accounts full', 0), ('accounts half', 50), ('accounts 95% used', 95)):
            reset = R._utc(reset0)
            while reset <= start: reset += dt.timedelta(days=7)
            cap = {'doc': {'measured_at': w, 'windows': [], 'accounts': [{'id': 'A', 'weekly_used_pct': used, 'resets_at': R.iso(reset, 0)}]}, 'pauses': []}
            terms = R.closing_inputs('.', r, ro, dur, cap, start)
            def draw(d, pauses):
                def b(c=None): return R.build_round_plan(ro, d, R.DEFAULT_CAPS, start, '11.0.0', 'x', 'x', roster_path=f'wave-r{r}-groups.json', round_n=r, legacy=legacy, capacity=c)
                here = {**cap, 'pauses': pauses}; seat = b(R.capacity_run(here, start))
                return R.apply_capacity(seat, here, b(), None)
            try: p = R.closing_plan(draw, dur, [], terms, start)
            except Exception as e: print(r, w, label, type(e).__name__, str(e)[:200]); break
            c = p['closing']
            if c['unread']: print(r, w, c['unread']); break
            err = lambda x: round((R._utc(x) - R._utc(tag)).total_seconds() / 86400, 1)
            print(f"r{r} {w} {label}: worklist {err(c['work_list_at']):+} d, date {c['at']} {err(c['at']):+} d | left to tag {-err(w)} d | wk weight {terms['pace']['week_weight']} ({terms['pace']['source']}) late {terms['late']['left']} parts {[x['hours'] for x in c['parts']]}")
        print('   stages', dict(st), 'roster', sha[:10])
if __name__ == '__main__':
    run(12, '2026-12-21T15:14:00Z', '2026-12-31T10:04:00Z', ['2026-12-23T12:00:00Z', '2026-12-25T12:00:00Z', '2026-12-28T12:00:00Z'], '2026-12-23T00:00:00Z')
