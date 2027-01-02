# show.py [context] <file>...: print every conflict region of a file with its line numbers and a little context;
# a side longer than 40 lines shows its first 10 and last 5, and says whether the base side sits unchanged inside ours
import sys
ctx = 3; args = sys.argv[1:]
if args and args[0].isdigit(): ctx = int(args.pop(0))
def cut(rows):
    return rows if len(rows) <= 40 else rows[:10] + [(None, f"       ... {len(rows) - 15} lines ...")] + rows[-5:]
def inside(o, b):
    return next((n for n in range(len(o) - len(b) + 1) if o[n:n + len(b)]==b), None)
for path in args:
    src = open(path, encoding="utf-8").read().split("\n"); i = 0
    while i < len(src):
        if not src[i].startswith("<<<<<<< "): i += 1; continue
        j = i
        while not src[j].startswith(">>>>>>> "): j += 1
        marks = [i] + [k for k in range(i + 1, j) if src[k].startswith("||||||| ")][:1]
        marks += [k for k in range(marks[-1] + 1, j) if src[k] in ("=" * 7,)][:1] + [j]
        print(f"##### {path}:{i + 1}-{j + 1}")
        for k in range(max(0, i - ctx), i): print(f"{k + 1:6d} {src[k][:200]}")
        sides = []
        for a, b in zip(marks, marks[1:]):
            print(f"{a + 1:6d} {src[a][:60]}")
            rows = [(k, src[k]) for k in range(a + 1, b)]; sides.append([r[1] for r in rows])
            for k, l in cut(rows): print(l if k is None else f"{k + 1:6d} {l[:200]}")
        print(f"{j + 1:6d} {src[j][:60]}")
        for k in range(j + 1, min(len(src), j + 1 + ctx)): print(f"{k + 1:6d} {src[k][:200]}")
        if len(sides) > 2 and sides[1]:
            print(f"  base ({len(sides[1])} lines) inside ours at offset {inside(sides[0], sides[1])}, inside theirs at offset {inside(sides[2], sides[1])} (None: not there unchanged)")
        i = j + 1
