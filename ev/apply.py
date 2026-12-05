import sys, pathlib
wt, path, old, new = sys.argv[1:5]
p = pathlib.Path(wt) / path; s = p.read_text(); n = s.count(old)
assert n == 1, f"{old!r} occurs {n}"
p.write_text(s.replace(old, new)); print("applied", path)
