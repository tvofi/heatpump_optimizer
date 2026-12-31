"""Has any git call of this job failed to fetch old contents?  Rule for part 1b.

    GIT_TRACE2_EVENT=<folder> set for the whole job; last step (always()):  python3 oldread.py <folder>

A checkout with --filter=blob:none fetches an old file when a program first reads it. Many programs here read a failed `git show` as "no such file".
Git itself writes down each such fetch: a child of class `promisor-fetch`, or a `git fetch ... --filter=blob:none --stdin` it starts. Any that ended
with a code other than 0, or never ended, is red, whichever program asked and whatever it made of the answer. No trace at all is red too."""
import glob, json, os, sys
d = sys.argv[1]; bad, n, files = [], 0, glob.glob(d + "/*") if os.path.isdir(d) else []
for f in files:
    kids, cmd = {}, "?"
    for l in open(f, errors="replace"):
        try: e = json.loads(l)
        except ValueError: continue
        if e.get("event") == "start": cmd = " ".join(e.get("argv", []))[:110]
        a = e.get("argv", [])
        if e.get("event") == "child_start" and "fetch" in a and ("--stdin" in a or "promisor" in str(e.get("child_class"))): kids[e["child_id"]] = cmd; n += 1
        if e.get("event") == "child_exit" and e.get("child_id") in kids:
            c = kids.pop(e["child_id"])
            if e.get("code"): bad.append((c, e["code"]))
    bad += [(c, "never ended") for c in kids.values()]
for c, r in bad[:5]: print(f"  OLD CONTENTS NOT READ: `{c}` -> {r}")
print(f"{len(files)} git calls traced, {n} fetched old contents, {len(bad)} failed"); sys.exit(1 if bad or not files else 0)
