# usage: h_paths.py <tree> <tracked-list>  -- slash paths in policy_lint.mjs comments that are untracked while the basename is tracked elsewhere.
import re, sys, os
t = set(open(sys.argv[2]).read().split()); names = {}
for p in t: names.setdefault(os.path.basename(p), []).append(p)
n = 0; L = set()
for i, l in enumerate(open(sys.argv[1] + "/tools/policy/policy_lint.mjs"), 1):
    m = re.match(r"\s*(//|\*|/\*)(.*)", l)
    if not m: continue
    for p in re.findall(r"(?<![\w/<*{$.-])((?:\.?[\w-]+/)+[\w.-]*\w\.(?:py|mjs|js|sh|md|mdc|json|yml))(?![\w/*])", m[2]):
        if p not in t and os.path.basename(p) in names and not any(q.endswith("/" + p) for q in t):
            n += 1; L.add(i); print(i, p, "->", names[os.path.basename(p)][:2])
print("moved mentions", n, "lines", len(L))
