"""join.py <repo>: patch against patch for each joined commit; then product lines the early commits added that the head no longer holds."""
import subprocess, sys, collections
R = sys.argv[1]; g = lambda *a: subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, check=True).stdout
def lines(c):
    out = collections.Counter(); f = None
    for l in g("show", "--format=", "-U0", "--no-renames", c).splitlines():
        if l.startswith("diff --git"): f = l.split(" b/")[-1]
        elif l[:1] in "+-" and not l.startswith(("+++", "---")): out[f, l] += 1
    return out
P = [("fe8fa4f60f", "054b8b7a3c"), ("bbd66bd967", "895c12a9a2"), ("f7d6eeece8", "3b83a55e44"), ("65093fe1b9", "272e3db69a"), ("d7fe903fc0", "a0ecb90f99")]
for a, b in P:
    x, y = lines(a), lines(b); print(a, "->", b, "lines", sum(x.values()), sum(y.values()), "only original", [(k[0].split("/")[-1], k[1][:60]) for k in (x - y)], "only joined", [(k[0].split("/")[-1], k[1][:60]) for k in (y - x)])
H = "3321d46ddb"; cache = {}
for a, b in P:
    for (f, l), n in lines(b).items():
        if l[0] == "+" and l[1:].strip() and f.startswith("custom_components") and f.endswith(".py"):
            if f not in cache: cache[f] = set(g("show", f"{H}:{f}").splitlines())
            if l[1:] not in cache[f]: print("gone at head:", b, f.split("/")[-1], l[1:].strip()[:150])
