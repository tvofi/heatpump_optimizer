import subprocess, sys, pathlib
root = pathlib.Path("/home/user/wtm"); f = root/"tools/pr/ci_predict.py"
orig = f.read_text()
M = {
 "M1-no-own-root": ("    search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)\n", "    search = SEARCH\n"),
 "M2-no-pkg-guard": ("    search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)\n", "    search = SEARCH if own in SEARCH else (*SEARCH, own)\n"),
 "M3-own-first": ("    search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)\n", "    search = SEARCH if own in SEARCH or pkg in tracked else (own, *SEARCH)\n"),
 "M4-sib-skip": ("            if f in files or (script, f) in imported:\n", "            if f in files:\n"),
 "M5-label-base": ('            kind = "UNDER-SCOPED INERT"\n', '            kind = "INERT READS"\n            if pairs is not None:\n                pairs.add((script, b))\n'),
 "M6-scripts-add": ("        if scripts is not None:\n            scripts.add(script)\n        sc, fr", "        sc, fr"),
 "M7-repair-guard": ('    if any(j == "closures" and l.startswith("UNDER-SCOPED INERT") for j, l in preds):\n', '    if False:\n'),
 "M8-from-spelling": ("                resolve(parts, search)\n                for a in node.names:\n                    resolve(parts + [a.name], search)\n", "                resolve(parts, SEARCH)\n                for a in node.names:\n                    resolve(parts + [a.name], SEARCH)\n"),
}
only=sys.argv[1:]
for name,(a,b) in M.items():
    if only and name not in only: continue
    assert orig.count(a)==1, name
    f.write_text(orig.replace(a,b))
    p = subprocess.run(["python3","-I","tools/pr/ci_predict.py","--self-test"],cwd=root,capture_output=True,text=True,timeout=900)
    fails=[l for l in p.stdout.splitlines() if "FAIL" in l]
    print(f"{name}: rc={p.returncode} fails={len(fails)}"); [print("   ",l.strip()[:150]) for l in fails[:12]]
    f.write_text(orig)
print("restored", f.read_text()==orig)
