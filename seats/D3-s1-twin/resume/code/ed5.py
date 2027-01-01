p = "pass2.py"
s = open(p).read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


rep('''            "tests/structure.py"} if CLASS else set()
''', '''            "tests/structure.py", *CHUNK} if CLASS else set()
if CLASS:       # shared with builders, 5 to 15 times slower: the same verdicts, a longer limit
    _run = R.disk_run
    R.disk_run = lambda script, timeout, *a, **k: _run(script, 8 * timeout, *a, **k)
''')
rep('''            R.append(W + "rows.jsonl", tag(r))
''', '''            if r["status"] == "survived" and script == "tests/entities.py":
                r["status"] = "recheck"       # one of its self-tests is red in any run but `python entities.py`
            R.append(W + "rows.jsonl", tag(r))
''')
rep('''    env = {**os.environ, "D3_WORK": W, "D3_SCRATCH": f"{TREES}scr{k}"}
    p = subprocess.Popen([sys.executable,''', '''    env = {**os.environ, "D3_WORK": W, "D3_SCRATCH": f"{TREES}scr{k}"}
    python = sys.executable
    if os.path.exists(ROOT + "/memo/ready"):
        python = ROOT + "/venv-memo/bin/python3"
        env.update(D3MEMO=ROOT + "/memo", D3MEMO_MODE="use")
    p = subprocess.Popen([python,''')
open(p, "w").write(s)
