"""C2 ruler: count repo paths (tests/ tools/ custom_components/ dev/ docs/ .github/ .claude/) named in the
D5 comment units of FILE that are neither a tracked file nor a tracked directory at the tree's HEAD.
Usage (from the tree root): python3 c2paths.py FILE [--list] [--src COPY]   (--src reads the units from COPY)"""
import sys, re, subprocess
sys.path.insert(0, 'tools/audit')
import text_ledger as tl
args = sys.argv[1:]
src = None
if '--src' in args:
    i = args.index('--src'); src = args[i + 1]; del args[i:i + 2]
f = args[0]
files = set(subprocess.check_output(['git', 'ls-files'], text=True).split('\n'))
dirs = {'/'.join(x.split('/')[:k]) for x in files for k in range(1, x.count('/') + 1)}
text = open(src).read() if src else tl.read('.', f)
bad = []
for uid, line, kind, t in tl.units_of(f, text, 'D5'):
    for p in set(re.findall(r'(?<![\w/.$-])((?:tests|tools|custom_components|dev|docs|\.github|\.claude)/[\w./<>*-]*[\w*])', t)):
        p = p.rstrip('.')
        if '*' in p or '<' in p: continue
        if p not in files and p not in dirs: bad.append((uid, line, p))
if '--list' in args:
    for b in bad: print(*b, sep='\t')
print(len(bad))
