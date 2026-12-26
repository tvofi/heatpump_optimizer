import json, subprocess
H = "25e21cba8e36db9b252c6994eee083f595340870"; M = "5b44b10d9568"
sh = lambda *a: subprocess.check_output(a, text=True)
r = lambda ref: json.loads(sh("git", "show", f"{ref}:tests/closures.json"))
files = set(sh("git", "ls-tree", "-r", "--name-only", H).split("\n"))
m, h = r(M), r(H); mem = {}
DEL = set(sh("git", "diff", "--name-only", "--diff-filter=D", M, H).split())
for x in ("19889418", "8d8c15c1", "06b41ffb", "7d02d97e", "8e5be100"):
    b = sh("git", "merge-base", M, x).strip(); mem[x] = (r(b), r(x))
for top in ("closures", "inert_reads"):
    for k in sorted(set(m[top]) | set(h[top])):
        want = set(m[top].get(k, []))
        for b, x in mem.values():
            bs, xs = set(b[top].get(k, [])), set(x[top].get(k, [])); want = (want | (xs - bs)) - (bs - xs)
        got = set(h[top].get(k, []))
        if got != want: print("SET", top, k, "extra", sorted(got - want)[:5], "missing", sorted(want - got)[:5])
        gone = [f for f in got if f in DEL]
        if gone: print("names a deleted file", top, k, gone[:4])
print("closures checked")
