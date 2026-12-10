import sys, json, subprocess, importlib.util
repo, refs = sys.argv[1], sys.argv[2:]
spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
tl = cs.text_ledger
cache = {}
for ref in refs:
    ls = subprocess.check_output(["git","-C",repo,"ls-tree","-r",ref],text=True).splitlines()
    blob = {l.split("\t",1)[1]: l.split()[2] for l in ls}
    tree = set(blob)
    sc = json.loads(subprocess.check_output(["git","-C",repo,"show",f"{ref}:dev/audit/config/scopes.json"],text=True))
    d = sc["D5"]; _, fo = cs.resolver(d, tree)
    need = {b for f in tree for b in [blob[f]] if (f, b) not in cache}
    files = set().union(*[fo(b) for bl in d["seats"].values() for b in bl if d["ledger"]["step"] in b["steps"]])
    todo = [f for f in files if (f, blob[f]) not in cache]
    if todo:
        p = subprocess.run(["git","-C",repo,"cat-file","--batch"], input="".join(blob[f]+"\n" for f in todo).encode(), capture_output=True).stdout
        i = 0
        for f in todo:
            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl+1:nl+1+size]; i = nl+1+size+1
            try: t = body.decode("utf-8")
            except UnicodeDecodeError: t = ""
            cache[f, blob[f]] = len(tl.units_of(f, t, "D5"))
    per = cs.ledger_units("D5", d, fo, lambda dim, f: cache[f, blob[f]])
    mx = d["ledger"]["max_units"]
    print(ref[:10], mx, "OVER" if max(per.values())>mx else "ok", " ".join(f"{s}:{n}" for s,n in per.items()), flush=True)
