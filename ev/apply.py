import sys
sys.path.insert(0, "/root/mut")
from mutants import M
name, path = sys.argv[1], sys.argv[2]
for n, f, old, new, s in M:
    if n == name:
        t = open(path).read()
        assert t.count(old) == 1, (name, t.count(old))
        open(path, "w").write(t.replace(old, new)); break
else: sys.exit(1)
