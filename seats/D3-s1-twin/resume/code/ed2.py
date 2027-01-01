p="ckpt.py"; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a)
    s=s.replace(a,b)
rep('''Commands: ckpt.py trace SCRIPT; ckpt.py run SCRIPT IDS.json OUT.jsonl (ids "null:<unit>" fork unmutated).
''','''  With D3MEMO set, two expensive deterministic calls answer from a clean run's record (d3memo.py says when).
Commands: ckpt.py trace SCRIPT; ckpt.py run SCRIPT IDS.json OUT.jsonl (ids "null:<unit>" fork unmutated);
  ckpt.py whole SCRIPT OUTDIR (one clean run to the end, its output kept: recording, and the check on it).
''')
rep('''    codes = [compile(ast.Module(body=[st], type_ignores=[])''','''    units.imports = {k for k, st in enumerate(tree.body) if isinstance(st, (ast.Import, ast.ImportFrom))}
    codes = [compile(ast.Module(body=[st], type_ignores=[])''')
rep('''def plan(script, ids):''','''def inside(nodes, line):
    """Whether `line` sits in a function's body, where no import runs it."""
    return any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.body[0].lineno <= line <= n.end_lineno
               for n in nodes) and not any(isinstance(n, ast.ClassDef) and n.lineno <= line <= n.end_lineno and any(
                   isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.lineno < n.lineno <= f.end_lineno
                   for f in nodes) for n in nodes)


def plan(script, ids):''')
rep('''            at[min(hit)].append(s)
''','''            at[min(hit)].append(dict(s, region=(a, b), inside=inside(nodes[f], s["line"])))
''')
rep('''        why = remap(site) if "file" in site else None
        settle()
''','''        loaded = "file" in site and any(getattr(m, "__file__", None) == os.path.abspath(site["file"])
                                        for m in list(sys.modules.values()))
        why = remap(site) if "file" in site else None
        if "file" in site and "d3memo" in sys.modules:
            sys.modules["d3memo"].set_mutant(site["file"], *site["region"],
                                             site["inside"] and loaded and u not in units.imports)
        settle()
''')
rep('''def run(script, ids, outp):
''','''def whole_inner(script, outdir, args):
    memo = sys.modules.get("d3memo")
    codes, g = enter(script, args)
    rc, t = 0, MONO()
    try:
        for c in codes:
            exec(c, g)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else int(e.code is not None)
    except BaseException:
        traceback.print_exc()
        rc = 1
    sys.stdout.flush()
    append(outdir + "/whole.jsonl", dict(script=script, rc=rc, secs=round(MONO() - t, 1), mode=os.environ.get(
        "D3MEMO_MODE", "") if memo else "", stats=memo.STATS if memo else {}))
    _exit(rc & 255)


def whole(script, outdir):
    """One clean run to the end: its output in OUTDIR/<script>.out, its time and d3memo's counts in whole.jsonl."""
    args, env = table().drive_spec(script, B)
    makedirs(outdir, exist_ok=True)
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PYTHONUNBUFFERED": "1", **env}
    with open(f"{outdir}/{Path(script).stem}.out", "w") as o, open(f"{outdir}/{Path(script).stem}.err", "w") as e:
        subprocess.run([sys.executable, os.path.abspath(__file__), "whole-inner", script, outdir, *args], env=env,
                       stdout=o, stderr=e, stdin=subprocess.DEVNULL, start_new_session=True)


def run(script, ids, outp):
''')
rep('''    elif a[1] == "run":
''','''    elif a[1] == "whole":
        whole(a[2], os.path.abspath(a[3]))
    elif a[1] == "whole-inner":
        whole_inner(a[2], a[3], a[4:])
    elif a[1] == "run":
''')
open(p,"w").write(s)
