import sys, json, subprocess, pathlib
root = pathlib.Path(sys.argv[1]); sys.path[:0] = [str(root/'tools/audit/seat'), str(root/'tools/audit'), str(root/'tools')]
import closeout as c
led = json.loads((root/'dev/audit/config/rotation.json').read_text()); sc = json.loads((root/'dev/audit/config/scopes.json').read_text())
pub = [d for d, e in led.items() if isinstance(e, dict) and d != 'DX0' and 'steps' in e]
NB = 'no bundle was handed to this round'
def ask(record, accept=('no-bundle',)):
    x = c.Ctx.__new__(c.Ctx); x.roster_path, x.main, x.accept_open = 'wave-r13-groups.json', 'origin/main', tuple(accept)
    x.git = lambda *a, **k: subprocess.CompletedProcess(a, 0, json.dumps(sc if a[1].endswith('scopes.json') else record), '')
    try: return c.round_open(x)
    except Exception as e: return f'{type(e).__name__}: {e}'
def whole():
    r = json.loads(json.dumps(led))
    for d in pub: r[d]['rounds']['13'] = {'coverage': {m: {'enumerator': 'e', 'universe': 2, 'examined': 2, 'not_reached': []} for m in r[d]['steps']}, 'unfinished': []}
    return r
def d15(row, left):
    r = whole(); e = r['D15']['rounds']['13']
    e['coverage']['M1'] = row; e['unfinished'] = [{'step': 'M1', 'what': w} for w in left]; return r
bare = {'universe': 1, 'examined': 0, 'not_reached': ['install-1']}
closed = {'universe': 1, 'examined': 1, 'not_reached': []}
show = lambda t, r: print(f'{t}\n   without: {ask(r, ())}\n   accepted no-bundle: {ask(r)}')
show('null: whole ledger', whole())
show('control: only the no-bundle reason', d15(bare, [NB]))
show('D3.M3 short', (lambda r: (r['D3']['rounds']['13']['coverage']['M3'].update(universe=9, examined=1), r)[1])(whole()))
show('D15.M1 short, no such reason', d15(bare, []))
show('no-bundle AND "the synthetic rehearsal crashed"', d15(bare, [NB, 'the synthetic rehearsal crashed']))
show('no-bundle AND an overdue carried item not examined', d15(bare, [NB, 'D15-s1: C1 (M1) is overdue under its rotation\'s bound and was not examined']))
show('only the TWIN had no bundle; the seat had one and left 2 of 3', d15({'universe': 3, 'examined': 1, 'not_reached': ['install-2', 'install-3']}, ['D15-s1-twin: ' + NB]))
show('no-bundle AND counts that do not close (5 of 9, none listed)', d15({'universe': 9, 'examined': 5, 'not_reached': []}, [NB]))
show('no-bundle, no row', (lambda r: (r['D15']['rounds']['13']['coverage'].pop('M1'), r)[1])(d15(bare, [NB])))
r = whole(); r['D3']['rounds']['13']['unfinished'] = [{'step': 'M3', 'what': NB}]; show('the same sentence on D3.M3', r)
