import subprocess, collections, sys
D1, M = sys.argv[1], sys.argv[2]
R = "."


def g(*a):
    return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, errors="replace").stdout


def changed(a, b):
    """{file: (added, removed)} counters."""
    out, f = {}, None
    for line in g("diff", "-U0", "--no-renames", a, b, "--", ".", ":!tests/mutation_ledger", ":!dev/audit/rounds", ":!tests/closures.json").splitlines():
        if line.startswith("+++ ") or line.startswith("--- "):
            n = line[4:]
            if n.startswith(("a/", "b/")):
                f = n[2:]
                out.setdefault(f, (collections.Counter(), collections.Counter()))
        elif line[:1] in "+-" and f:
            t = line[1:].strip()
            if len(t) > 3:
                out[f][0 if line[0] in "+" else 1][t] += 1
    return out


members = dict(x.split(":") for x in "config-flow:ea9f52cb inputs:e586a2f4 act-life:33b5aef4 money:d95f382e m2p5:9d94d8cf M3:6f7ec1d1 class-close:b8a0b437 learner2:f988e0f2 m2p4:7b2942ed own:4b13bf22 own2:c3b59449e6 own3:7b1cefbaad own4:6f65e3a7d8 own5:66f87cfed2 own6:c2353cc210".split())
join = changed(M, D1)
text = {}
allow = collections.defaultdict(set)
drop = collections.defaultdict(set)
for name, h in members.items():
    if name.startswith("own"):
        ch = changed(h + "^", h)
    else:
        base = g("merge-base", h, M).strip()
        ch = changed(base, h)
    lost = collections.defaultdict(list)
    n = 0
    for f, (add, rem) in ch.items():
        allow[f] |= set(add)
        drop[f] |= set(rem)
        if f not in text:
            text[f] = {x.strip() for x in g("show", f"{D1}:{f}").splitlines()}
        for t in add:
            n += 1
            if t not in text[f]:
                lost[f].append(t)
    print(f"## {name} {h}: {n} added lines, {sum(map(len, lost.values()))} not in D1")
    for f, ls in lost.items():
        print("  ", f, len(ls))
        for t in ls[:6 if f.startswith("custom") else 2]:
            print("      ", t[:190])
print("## lines D1 adds or drops against main that no member adds or drops")
for f, (add, rem) in join.items():
    a = [t for t in add if t not in allow[f]]
    r = [t for t in rem if t not in drop[f] and t not in allow[f]]
    if a or r:
        print("  ", f, "added", len(a), "dropped", len(r))
        for t in a[:8]:
            print("      +", t[:190])
        for t in r[:8]:
            print("      -", t[:190])
