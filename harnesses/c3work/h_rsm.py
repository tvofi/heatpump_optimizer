import sys, ast, importlib.util, re
p = sys.argv[1]
s = importlib.util.spec_from_file_location("rsm", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
doc = " ".join((m.__doc__ or "").split())
named = set(re.findall(r"one-occurrence replacement in `([\w.]+)`", doc))
named |= set(re.findall(r"\(M\d+: `([\w.]+)`\)", doc))
off = [k for k, edits in m.PLANTS.items() for (f, *_r) in edits if f.split("/")[-1] not in named]
print(len(off))
