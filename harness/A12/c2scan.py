"""Extract path-like and identifier-like tokens from D5 units and check each resolves at the tree root.
Usage: python3 c2scan.py UNITS.json --root WT  -> TSV uid, token, kind, found"""
import json, re, subprocess, sys, os
d = json.load(open(sys.argv[1])); root = sys.argv[3] if len(sys.argv) > 3 else '.'
files = subprocess.check_output(['git', '-C', root, 'ls-files'], text=True).splitlines() if os.path.exists(os.path.join(root, '.git')) else subprocess.check_output(['find', '.', '-type', 'f'], cwd=root, text=True).replace('./', '').splitlines()
fset = set(files)
base = {}
for f in files:
    base.setdefault(os.path.basename(f), []).append(f)
dirs = set()
for f in files:
    p = f
    while '/' in p:
        p = p.rsplit('/', 1)[0]; dirs.add(p)
PATH = re.compile(r"(?<![\w./-])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|json|md|sh|yml|yaml|txt|tsv|mdc|toml|cfg))\b")
DIR = re.compile(r"(?<![\w./-])((?:\.?[\w-]+/)+)(?=[\s`'),.;:]|$)")
ok = []
cache = {}
def grep(tok):
    if tok not in cache:
        r = subprocess.run(['grep', '-rqF', '--exclude-dir=.git', tok, '.'], cwd=root)
        cache[tok] = r.returncode == 0
    return cache[tok]
for uid, u in d.items():
    t = u['text']
    for m in PATH.finditer(t):
        p = m.group(1)
        if p in fset or p in dirs: res = 'path'
        elif os.path.basename(p) in base: res = 'basename'
        elif any(f.endswith('/' + p) for f in files): res = 'suffix'
        else: res = 'MISSING'
        print(f"{uid}\t{p}\tpath\t{res}")
    for m in DIR.finditer(t):
        p = m.group(1).rstrip('/')
        if p.startswith(('http', 'www')) or len(p) < 3: continue
        res = 'dir' if (p in dirs or any(x.endswith('/' + p) or x == p for x in dirs)) else 'MISSING'
        print(f"{uid}\t{p}/\tdir\t{res}")
    for m in re.finditer(r"`([^`\n]{2,80})`", t):
        tok = m.group(1).strip()
        # identifier-ish: pick the longest word-like token
        words = re.findall(r"[A-Za-z_][\w.-]*[A-Za-z0-9_]", tok)
        for w in words:
            if len(w) < 5 or not re.search(r"[_.A-Z]|[a-z][A-Z]", w): continue
            print(f"{uid}\t{w}\tbacktick\t{'found' if grep(w) else 'MISSING'}")
