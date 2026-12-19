"""D5 k3 c7 harness: per FILE, count comment units whose claim the code (or the tracked tree) contradicts.
Run from the tree root:  python3 h7.py FILE [--src COPY]   (--src: read FILE's comments from COPY; code from the tree)
Prints one integer. Each count is keyed on an executed reading of the code or tree, compared with the number,
name or path the comment states (parsed from FILE's text, so a fixed comment moves the count)."""
import sys, os, re, ast, subprocess, importlib.util, datetime as dt, json
args = sys.argv[1:]
src = None
if '--src' in args:
    i = args.index('--src'); src = args[i + 1]; del args[i:i + 2]
f = args[0]
text = open(src or f).read()
norm = re.sub(r'\n\s*(?:#:?|//)? ?', ' ', text)  # comment lines joined, markers dropped
sys.path.insert(0, 'tests'); sys.path.insert(0, 'custom_components'); sys.path.insert(0, 'tools/audit')
tracked = set(subprocess.check_output(['git', 'ls-files'], text=True).split('\n'))
HERE = os.path.dirname(os.path.abspath(__file__))

def c2paths():
    out = subprocess.check_output([sys.executable, os.path.join(HERE, 'c2paths.py'), f] + (['--src', src] if src else []), text=True)
    return int(out.split()[-1])

def open_meteo():
    doc = ast.get_docstring(next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == '_load_module'))
    said = set(re.findall(r'\.(\w+)', doc.split('\n')[0]))
    real = set(re.findall(r'^from \.(\w+) import', open('custom_components/heatpump_optimizer/open_meteo.py').read(), re.M))
    return len(real - said)

def optimality():
    # the comment's claim: thermostat 0.35x and guess 0.20x seeds are two-zone only, "mirroring _space_only_starts"
    if '(mirroring _space_only_starts)' not in text: return 0
    import numpy as np
    from profiles import house, DT
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    import heatpump_optimizer.optimizer as o
    n = 96; pr = np.linspace(0.5, 2.0, n); ref = np.full(n, 1.0); pmax = 3.0
    m = ThermalModel(ThermalParameters.from_config(house(two_zone=False)))
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
    sp = o._space_only_starts(m, st, 21.0, np.full(n, 1.5), ref, pr, [(0.0, pmax)] * n, pmax, DT)
    t035 = o._price_ranked_start(pr, float(ref.sum() * DT) * o._LOW_ENERGY_START_FRACTION, pmax, DT)
    dh = o._dhw_space_starts(np.full(n, 1.5), np.full(n, 1.5), ref, np.full(n, pmax), pr, pmax, DT, False)
    return int(any(np.array_equal(s, t035) for s in sp) != any(np.array_equal(s, np.minimum(t035, pmax)) for s in dh))

def plants():
    tree = ast.parse(text)
    fn = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    pa = fn['_pa_result']; said = set(re.findall(r"'(.)'", ast.get_docstring(pa)))
    used = set()
    for n in ast.walk(pa):
        if isinstance(n, ast.Compare) and isinstance(n.ops[0], (ast.In, ast.Eq)):
            for c in n.comparators:
                if isinstance(c, ast.Constant) and isinstance(c.value, str): used |= set(c.value)
    import profiles
    t = profiles.weather('winter_cold', dt.datetime(2025, 1, 13))[0]
    lo, hi = map(float, re.search(r'\((-?\d+) to (-?\d+) degC', ast.get_docstring(fn['_hp_learned_derate'])).groups())
    return len(used - said) + (round(float(t.min())) != lo) + (round(float(t.max())) != hi)

def profiles_():
    spec = importlib.util.spec_from_file_location('p', 'tests/profiles.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    names = re.findall(r'profile == "(\w+)"', open('tests/profiles.py').read().split('def weather')[0])
    lo, hi = map(float, re.search(r'ratio of (-?[\d.]+)(?:-| to )(-?[\d.]+)', text).groups())
    bad = 0
    for n in names:
        if n == 'winter_narrow': continue
        p = P.prices(n, dt.datetime(2026, 1, 15)); r = round(p.min() / p.max(), 2)
        bad += not (lo - 1e-9 <= r <= hi + 1e-9)
    s = list(map(int, re.search(r'sharp (\d+)-(\d+) and (\d+)-(\d+) peaks', text).groups()))
    said = set(range(s[0], s[1] + 1)) | set(range(s[2], s[3] + 1))
    p = P.prices('winter_typical', dt.datetime(2026, 1, 15)); h = P._h(dt.datetime(2026, 1, 15))
    return bad + (said != {int(x) for x in h[p >= 2.0]})

def replay():
    m = re.search(r"``(\w+\.py)``'s TIBBER_\*", text)
    if not m: return 0
    hits = [p for p in tracked if p.endswith('/' + m.group(1)) and p.startswith(('tools/', 'custom_components/'))]
    return int(not any(re.search(r'^TIBBER_\w+\s*=', open(p).read(), re.M) for p in hits))

def run_sh():
    bad = c2paths()
    # lane cap: execute run.sh's own lane-count lines with nproc answering 16
    lines = open('tests/run.sh').read().split('\n')
    a = next(i for i, l in enumerate(lines) if l.startswith('JOBS="${GATE_JOBS:-}"'))
    b = next(i for i in range(a, len(lines)) if lines[i].startswith('[ "$JOBS" -lt 1 ]'))
    fake = '/tmp/c7-fake-nproc'; os.makedirs(fake, exist_ok=True)
    open(fake + '/nproc', 'w').write('#!/bin/sh\necho 16\n'); os.chmod(fake + '/nproc', 0o755)
    cap = int(subprocess.run(['bash', '-c', '\n'.join(lines[a:b + 1]) + '\necho "$JOBS"'], capture_output=True, text=True,
                             env={**os.environ, 'PATH': fake + ':' + os.environ['PATH'], 'GATE_JOBS': ''}).stdout.split()[-1])
    words = {'two': 2, 'three': 3, 'four': 4, 'five': 5}
    m = re.search(r'interleaved output from (\w+) concurrent scripts', norm)
    bad += bool(m) and words.get(m.group(1), 0) != cap
    # "the closure.py argument N entries up": count case arms between closure.py) and coverage_ratchet.py|...)
    arms = re.findall(r'^\s+([\w.|]+)\) continue ;;', open('tests/run.sh').read(), re.M)
    dist = arms.index('coverage_ratchet.py|mutation_table.py') - arms.index('closure.py')
    m = re.search(r'the closure\.py argument (\w+) entries up', norm)
    bad += bool(m) and (int(m.group(1)) if m.group(1).isdigit() else words.get(m.group(1), -1)) != dist
    return bad

def structure():
    bad = c2paths()
    doc = ast.get_docstring(ast.parse(text))
    b = json.load(open('tests/structure_budgets.json'))
    vals = [v for k, v in b.items() if k != 'recorded_at']
    bad += ('(plus one fraction)' in doc) and all(isinstance(v, int) for v in vals)
    names = re.findall(r'^  (coordinator_\w+) /\s', doc, re.M) + re.findall(r'^  (coordinator_\w+)\s{2,}', doc, re.M)
    bad += sum(1 for n in names if n not in b)
    for path, line in re.findall(r'``(coordinator\.py):(\d+)``', text):
        src_line = open('custom_components/heatpump_optimizer/' + path).read().split('\n')[int(line) - 1]
        bad += 'max_abs_component' not in src_line
    return bad

def stress():
    tree = ast.parse(open('tests/stress.py').read())
    consts = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Call):
            a = n.value.args
            if len(a) == 1 and isinstance(a[0], ast.Call) and len(a[0].args) == 2 and isinstance(a[0].args[1], ast.Constant):
                consts[n.targets[0].id] = float(a[0].args[1].value)
    ratio, wob = consts['SOLVE_BUDGET_RATIO'], consts['SOLVE_RATIO_WOBBLE']
    live = ratio * wob
    rec = max(v['ratio'] for v in json.load(open('tests/stress_budgets.json')).values() if isinstance(v, dict) and 'ratio' in v)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'SolverWork')
    seams = sum(1 for s in cls.body if isinstance(s, ast.Assign) and isinstance(s.value, ast.Attribute)
                and isinstance(s.value.value, ast.Name) and s.value.value.id == 'ThermalModel')
    bad = 0
    m = re.search(r'against this ([\d.]+) ceiling', text); bad += bool(m) and abs(float(m.group(1)) - ratio) > 0.01
    m = re.search(r'keeps the live ceiling \(([\d.]+)x\)', text); bad += bool(m) and abs(float(m.group(1)) - live) > 1
    m = re.search(r'dearest recorded ratio \(2 x ([\d.]+) = ', text); bad += bool(m) and abs(float(m.group(1)) - rec) > 0.01
    bad += ('is the M1-derived detection floor' in text) and abs(ratio - 782.11) > 0.01
    m = re.search(r'\(([\d.]+)x its reference on this box today', norm); bad += bool(m) and abs(float(m.group(1)) - rec) > 0.01
    m = re.search(r'which ([\d.]+) \(the live ceiling\) covers', text); bad += bool(m) and abs(float(m.group(1)) - live) > 1
    bad += len(re.findall(r'\bthe two simulate seams\b', norm)) * (seams != 2)
    return bad

def typing_ruler():
    words = {'three': 3, 'four': 4, 'five': 5, 'six': 6}
    m = re.search(r'^([A-Z]+) GUARDS,', text, re.M)
    said = words.get(m.group(1).lower(), 0) if m else 0
    out = subprocess.run([sys.executable, 'tests/typing_ruler.py'], capture_output=True, text=True,
                         env={**os.environ, 'PYTHONPATH': 'tests/hastub'}).stdout
    ran = max((int(x) for x in re.findall(r'(?i)\bguard (\d)\b', out)), default=0)
    return int(ran > said)

def solar_alignment():
    return len(re.findall(r'\(item \d+\)|\(#1\) ', text))

def plan_view():
    return len(re.findall(r'\(items \d+, \d+\)', text))

fns = {'tests/open_meteo.py': open_meteo, 'tests/optimality.py': optimality, 'tests/plants.py': plants,
       'tests/profiles.py': profiles_, 'tests/replay.py': replay, 'tests/run.sh': run_sh, 'tests/structure.py': structure,
       'tests/stress.py': stress, 'tests/typing_ruler.py': typing_ruler, 'tests/solar_alignment.py': solar_alignment,
       'tests/plan_view.py': plan_view}
print(fns[f]())
