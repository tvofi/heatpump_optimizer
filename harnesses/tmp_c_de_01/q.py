"""Query the code from the export root. Usage:
  q.py grep FILE REGEX         count + first matching line of REGEX in custom_components/heatpump_optimizer/FILE (glob ok)
  q.py opt KEY                 the options table row (_OPTION_FIELDS) for KEY: default, min, max, unit
  q.py wired KEY               files outside const.py/config_flow.py/translations that read const CONF_* whose value is KEY
  q.py field STEP KEY          KEY in the rendered options STEP schema (schemas.json, produced by schemas.py), Optional/Required
  q.py svc SERVICE [FIELD]     services.yaml entry/field with selector
  q.py issue ID                files raising repair-issue ID (string literal or constant)
  q.py state VALUE FILE        VALUE literal present in FILE
"""
import sys, re, glob, json, os
B = 'custom_components/heatpump_optimizer/'
D = os.path.dirname(os.path.abspath(__file__)) + '/'
a = sys.argv[1:]
def grep(fpat, rx, show=True):
    r = re.compile(rx); hits = []
    for f in sorted(glob.glob(B + fpat)):
        for n, line in enumerate(open(f, encoding='utf-8'), 1):
            if r.search(line): hits.append(f'{f[len(B):]}:{n}: {line.strip()[:140]}')
    return hits
if a[0] == 'grep':
    h = grep(a[1], a[2]); print(f'matches={len(h)}', ' || '.join(h[:3]))
elif a[0] == 'opt':
    rows = json.load(open(D + 'optfields.json')); print(a[1], rows.get(a[1]))
elif a[0] == 'wired':
    names = [m.group(1) for m in re.finditer(r'^(CONF_\w+)(?::\s*Final)?\s*=\s*"%s"' % re.escape(a[1]), open(B + 'const.py').read(), re.M)]
    files = set()
    for nm in names:
        for f in glob.glob(B + '*.py'):
            if os.path.basename(f) in ('const.py', 'config_flow.py'): continue
            s = open(f, encoding='utf-8').read()
            if re.search(r'\b%s\b' % nm, s): files.add(os.path.basename(f))
    for f in glob.glob(B + '*.py'):
        if os.path.basename(f) in ('const.py', 'config_flow.py'): continue
        s = open(f, encoding='utf-8').read()
        if re.search(r'\.%s\b' % re.escape(a[1]), s) or re.search(r'^\s+%s\s*:' % re.escape(a[1]), s, re.M) or re.search(r'["\']%s["\']' % re.escape(a[1]), s): files.add(os.path.basename(f))
    print(a[1], 'const', names, 'readers', len(files), sorted(files)[:6])
elif a[0] == 'field':
    s = json.load(open(D + 'schemas.json'))[a[1]]['fields']; print(a[1], a[2], s.get(a[2], 'ABSENT'))
elif a[0] == 'svc':
    import yaml
    y = yaml.safe_load(open(B + 'services.yaml'))
    e = y.get(a[1]); 
    if e is None: print('ABSENT service', a[1])
    elif len(a) > 2: print(a[1], a[2], json.dumps((e.get('fields') or {}).get(a[2], 'ABSENT'), default=str)[:300])
    else: print(a[1], 'fields', sorted((e.get('fields') or {}).keys()))
elif a[0] == 'issue':
    h = grep('*.py', r'["\']%s["\']' % re.escape(a[1])); print(f'issue {a[1]} literal_hits={len(h)}', ' || '.join(h[:2]))
elif a[0] == 'state':
    h = grep(a[2], re.escape(a[1])); print(f'{a[1]} hits={len(h)}', ' || '.join(h[:2]))
elif a[0] == 'label':
    # a UI name quoted in de text: present as a de.json leaf string or a card de string
    de = json.load(open(B + 'translations/de.json'))
    labels = set()
    def walk(v):
        if isinstance(v, dict):
            for x in v.values(): walk(x)
        elif isinstance(v, str): labels.add(v.strip())
    walk(de)
    card = open(B + 'www/heatpump-optimizer-card.js', encoding='utf-8').read()
    for t in a[1:]:
        print(repr(t), 'de.json' if t in labels else ('card' if '"%s"' % t in card else 'ABSENT'))
