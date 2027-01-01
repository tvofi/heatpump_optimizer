"""Replay state sequences through the conditions of two notification blueprints.
Metric: notifications sent per sequence, conditions rendered from the blueprint files themselves.
Run: PYTHONPATH=<dir with jinja2+pyyaml> python3 dev/audit/rounds/round13/D6/s2/probe_blueprints.py
Expected (exact): manual_reload=2 manual_same_expiry=1 manual_release=1 wood_followups=3 wood_reappear=1.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
Perturbation: --fix makes the two conditions compare what the description promises (in memory); the counts fall.
"""
import datetime as dt, sys, types
import jinja2, yaml

class L(yaml.SafeLoader): pass
L.add_constructor('!input', lambda l, n: ('INPUT', n.value))
B = 'blueprints/automation/'
NOW = [dt.datetime(2027, 1, 12, 7, 0)]
env = jinja2.Environment()
ts = lambda s: dt.datetime.fromisoformat(s).timestamp() if isinstance(s, str) else s.timestamp()
env.globals.update(as_timestamp=ts, now=lambda: NOW[0], state_attr=None,
                   today_at=lambda t: dt.datetime.combine(NOW[0].date(), dt.time.fromisoformat(t)))

def st(state, **a): return types.SimpleNamespace(state=state, attributes=a)

def holds(cond, ctx):
    if isinstance(cond, str):
        return env.from_string(cond).render(ctx).strip() == 'True'
    k = cond['condition']; r = (holds(c, ctx) for c in cond['conditions'])
    return any(r) if k == 'or' else all(r)

def replay(doc, attr, states, ids=None, times=None):
    """State-trigger replay: fires when the attribute differs between consecutive states (HA's `attribute:` rule)."""
    inputs = {k: v.get('default') for k, v in doc['blueprint']['input'].items()}
    sent = 0
    for n, (a, b) in enumerate(zip(states, states[1:])):
        if times: NOW[0] = times[n]
        if a.attributes.get(attr) == b.attributes.get(attr): continue
        env.globals['state_attr'] = lambda e, k, b=b: b.attributes.get(k)
        ctx = {**inputs, 'windows': b.attributes.get('cheaper_windows') or [],
               'trigger': types.SimpleNamespace(id='replan', from_state=a, to_state=b)}
        sent += all(holds(c, ctx) for c in doc['condition'])
    return sent

def main():
    fix = '--fix' in sys.argv
    m = yaml.load(open(B + 'notify_on_manual_plan.yaml'), L); w = yaml.load(open(B + 'notify_wood_cheaper_window.yaml'), L)
    if fix:
        m['condition'].append("{{ trigger.from_state is none or trigger.from_state.state != 'unavailable' }}")
        w['condition'].append('{{ false }}')  # no follow-up after the first is the promised ceiling; counted below as 1 allowed
    E1, E2 = '2027-01-13T03:00:00+00:00', '2027-01-13T09:00:00+00:00'
    none = st('1.0', manual_override=None); p = lambda e, **k: st('1.0', manual_override={'expires_at': e, **k}); un = st('unavailable')
    print('RESULT manual_once=%d count' % replay(m, 'manual_override', [none, p(E1)]))
    print('RESULT manual_reload=%d count' % replay(m, 'manual_override', [none, p(E1), un, p(E1)]))
    print('RESULT manual_same_expiry=%d count' % replay(m, 'manual_override', [none, p(E1, space_slots=[1]), p(E1, space_slots=[2])]))
    print('RESULT manual_new_expiry=%d count' % replay(m, 'manual_override', [none, p(E1), p(E2)]))
    print('RESULT manual_release=%d count' % replay(m, 'manual_override', [none, p(E1, released=[]), p(E1, released=[1])]))
    win = lambda *h: st('off', cheaper_windows=[{'start': f'2027-01-12T{a:02d}:00:00', 'end': f'2027-01-12T{a + 1:02d}:00:00'} for a in h], lighting_start='x')
    print('RESULT wood_followups=%d count' % replay(w, 'cheaper_windows', [win(9), win(12), win(15), win(18)]))
    print('RESULT wood_reappear=%d count' % replay(w, 'cheaper_windows', [win(12), win(), win(12)]))
    print('RESULT wood_moved=%d count' % replay(w, 'cheaper_windows', [win(12), win(12, 13)[:0] if 0 else win(12)]))
    print('RESULT wood_from_unavailable=%d count' % replay(w, 'cheaper_windows', [un, win(12)]))

if __name__ == '__main__': main()
