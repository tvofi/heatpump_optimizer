import sys, json, subprocess, pathlib  # after the reviewer's close.py: scopes.json is read as committed
root = pathlib.Path(sys.argv[1]); sys.path[:0] = [str(root/'tools/audit/seat'), str(root/'tools/audit'), str(root/'tools')]
import closeout as c
led = json.loads((root/'dev/audit/config/rotation.json').read_text())
pub = [d for d, e in led.items() if isinstance(e, dict) and d != 'DX0']
ACCEPT = []
def ask(record, n=13):
    x = c.Ctx.__new__(c.Ctx); x.accept_open = ACCEPT; x.roster_path, x.main = f'wave-r{n}-groups.json', 'origin/main'
    x.git = lambda *a, **k: subprocess.CompletedProcess(a, 0, (root/'dev/audit/config/scopes.json').read_text() if a[1].endswith('scopes.json') else json.dumps(record), '')
    try: return c.round_open(x)
    except Exception as e: return f'{type(e).__name__}: {e}'
def whole():
    r = json.loads(json.dumps(led))
    for d in pub: r[d]['rounds']['13'] = {'coverage': {m: {'enumerator': 'e', 'universe': 2, 'examined': 2, 'not_reached': []} for m in r[d]['steps']}, 'unfinished': []}
    return r
show = lambda t, r, n=13: print(f'{t}: {ask(r, n)}')
show('null control, whole record', whole())
r = whole(); r['D3']['rounds']['13']['coverage']['M3']['not_reached'] = ['x']; show('positive control, one step short', r)
r = whole(); del r['D3']['rounds']['13']; show('D3 has no round-13 entry', r)
r = whole(); [r[d]['rounds'].pop('13') for d in pub if d != 'D5']; show('only D5 recorded, 17 dimensions absent', r)
r = whole(); del r['D3']['rounds']['13']['coverage']['M3']; show('D3.M3 absent from coverage', r)
r = whole(); r['D3']['rounds']['13']['coverage'] = {}; show('D3 coverage empty', r)
r = whole(); r['D3']['rounds']['13']['coverage']['M3'].update(universe=0, examined=0); show('D3.M3 universe 0', r)
r = whole(); r['D3']['rounds']['13']['coverage']['M3'].update(universe=9, examined=1); show('D3.M3 1 of 9, not_reached empty', r)
r = whole(); r['D15']['rounds']['13']['coverage'] = {m: {'universe': 0, 'examined': 0, 'not_reached': []} for m in r['D15']['steps']}; show('D15 handed no bundle', r)

r = whole(); r['D15']['rounds']['13'] = {'coverage': {m: {'universe': 1, 'examined': 0, 'not_reached': ['install-1']} for m in r['D15']['steps']}, 'unfinished': [{'step': m, 'what': 'no bundle was handed to this round'} for m in r['D15']['steps']]}
show('no bundle, reason recorded', r); ACCEPT = ['no-bundle']; show('... accepted by name', r)
