"""D10 docs-* harness (group D).
Run from WT root: PYTHONPATH=tests/hastub python3 <this> [--list]
Universe (production): custom_components/heatpump_optimizer/strings.json
  config.step.*.data (+sections.*.data)  -> installation parameters (docs-installation-parameters)
  options.step.*.data (+sections.*.data) -> configuration parameters (docs-configuration-parameters)
  services.yaml actions and their fields -> docs-actions
Key of the count: a field is DOCUMENTED when its English UI label (strings.json value,
normalised: lowercase, markdown stripped, whitespace collapsed; also with a trailing
parenthetical removed) or its key appears in the user docs (README.md + docs/*.md, top level).
An action field is documented when its key appears in that action's own doc block
(its table row plus its **`name`** paragraph in docs/configuration.md, README Services section).
Also counts trigger/condition platform files (docs-triggers/docs-conditions vacuity).
"""
import json, os, re, sys, glob
import yaml
C = 'custom_components/heatpump_optimizer'
LIST = '--list' in sys.argv

def norm(t):
    t = t.lower()
    t = re.sub(r'[*_`\\]', '', t)
    t = t.replace('\u00a0', ' ')
    return re.sub(r'\s+', ' ', t).strip()

docs_files = ['README.md'] + sorted(glob.glob('docs/*.md'))
raw = {f: open(f, encoding='utf-8').read() for f in docs_files}
corpus = norm('\n'.join(raw.values()))

s = json.load(open(f'{C}/strings.json', encoding='utf-8'))

def fields(flow):
    out = {}
    for step, v in s[flow]['step'].items():
        for k, lab in (v.get('data') or {}).items():
            out.setdefault(k, (lab, f'{flow}.{step}'))
        for sec, sv in (v.get('sections') or {}).items():
            for k, lab in (sv.get('data') or {}).items():
                out.setdefault(k, (lab, f'{flow}.{step}.{sec}'))
    return out

def documented(k, lab):
    cands = {norm(lab)}
    stripped = re.sub(r'\s*\([^)]*\)\s*$', '', lab)
    cands.add(norm(stripped))
    cands = {c for c in cands if len(c) >= 4}
    if any(c in corpus for c in cands):
        return True
    return re.search(r'(?<![a-z0-9_])' + re.escape(k.lower()) + r'(?![a-z0-9_])', corpus) is not None

for flow, metric in (('config', 'install_fields'), ('options', 'option_fields')):
    f = fields(flow)
    miss = sorted((v[1], k, v[0]) for k, v in f.items() if not documented(k, v[0]))
    print(f'RESULT {metric}_universe={len(f)}')
    print(f'RESULT {metric}_undocumented={len(miss)}')
    if LIST:
        for m in miss: print('  MISS', *m, sep=' | ')

# actions
svc = yaml.safe_load(open(f'{C}/services.yaml', encoding='utf-8'))
cfg = raw['docs/configuration.md']
svc_sec = cfg[cfg.index('\n## Services'):]
svc_sec = svc_sec[:svc_sec.index('\n## ', 5)]
readme_sec = raw['README.md'][raw['README.md'].index('\n## Services'):]
readme_sec = readme_sec[:readme_sec.index('\n## ', 5)]
def block(name):
    parts = []
    for sec in (svc_sec, readme_sec):
        for line in sec.split('\n'):
            if line.startswith('|') and f'`{name}`' in line:
                parts.append(line)
        m = re.search(r'\*\*`' + re.escape(name) + r'`\*\*.*?(?=\n\*\*`|\n### |\Z)', sec, re.S)
        if m: parts.append(m.group(0))
    return '\n'.join(parts)
nf = 0; nmiss = 0; adoc = 0
for name, v in svc.items():
    b = block(name)
    if b.strip(): adoc += 1
    elif LIST: print('  MISS-ACTION', name)
    for fk in ((v or {}).get('fields') or {}):
        nf += 1
        if not re.search(r'(?<![a-z0-9_])' + re.escape(fk) + r'(?![a-z0-9_])', b):
            nmiss += 1
            if LIST: print('  MISS-FIELD', name, fk, sep=' | ')
print(f'RESULT actions_universe={len(svc)}')
print(f'RESULT actions_undocumented={len(svc)-adoc}')
print(f'RESULT action_fields_universe={nf}')
print(f'RESULT action_fields_undocumented={nmiss}')
tc = [p for p in os.listdir(C) if re.match(r'(device_)?(trigger|condition)s?\.py$', p)]
print(f'RESULT trigger_condition_platform_files={len(tc)}')

# removal: every per-entry/integration store key built by production is named in README ### Removal
import ast
rm = raw['README.md']; rm = rm[rm.index('\n### Removal'):]; rm = rm[:rm.index('\n## ', 5)]
suffixes = set()
for f in glob.glob(f'{C}/*.py'):
    src = open(f, encoding='utf-8').read()
    for m in re.finditer(r'f"\{DOMAIN\}_\{[^}]*entry_id\}_([a-z_]+)"', src):
        suffixes.add(m.group(1))
    for m in re.finditer(r'"\{DOMAIN\}_\{[^}]*\}_([a-z_]+)"|f"\{DOMAIN\}_\{entry_id\}_\{([a-z_]+)', src):
        pass
undoc = sorted(x for x in suffixes if f'heatpump_optimizer_<entry id>_{x}`' not in rm)
print(f'RESULT removal_store_keys_universe={len(suffixes)}')
print(f'RESULT removal_store_keys_undocumented={len(undoc)}')
m = re.search(r'in (\d+) files under', rm)
print(f'RESULT removal_stated_count={m.group(1) if m else -1}')
print(f'RESULT removal_section_present={int(bool(rm.strip()))}')
if LIST:
    for x in undoc: print('  MISS-STORE', x)
