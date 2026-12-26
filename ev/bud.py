import json, subprocess, sys
r = lambda ref, f: json.loads(subprocess.check_output(["git", "show", f"{ref}:{f}"]))
mb, b, t, c = sys.argv[1:]
f = "tests/structure_budgets.json"
M, B, T, C = (r(x, f) for x in (mb, b, t, c))
for k in sorted(set(M) | set(B) | set(T) | set(C)):
    v = [x.get(k) for x in (M, B, T, C)]
    if len(set(map(str, v))) > 1: print("budget main/outside/tools/C", k, v)
f = "tests/closures.json"
M, B, T, C = (r(x, f) for x in (mb, b, t, c))
for top in C:
    if not isinstance(C[top], dict): print(top, C[top] if len(str(C[top])) < 90 else "", [x.get(top) == C[top] for x in (M, B, T)]); continue
    for k in set(M.get(top, {})) | set(B.get(top, {})) | set(T.get(top, {})) | set(C[top]):
        m, x, y, z = (q.get(top, {}).get(k) for q in (M, B, T, C))
        if not all(isinstance(q, list) for q in (m, x, y, z)):
            want = y if x == m else x
            if z != want: print("scalar", top, k, str((m, x, y, z))[:200])
            continue
        m, x, y, z = map(set, (m, x, y, z))
        want = (x | y) - (m - x) - (m - y)
        if z != want: print("SET", top, k, "extra", sorted(z - want)[:4], "missing", sorted(want - z)[:4])
print("closures compared", list(C))
