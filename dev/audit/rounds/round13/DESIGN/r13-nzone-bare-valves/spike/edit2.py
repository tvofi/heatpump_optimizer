for p, fn in (("bare.py", "pool.imap(fn, jobs)"), ("fail.py", "pool.imap(fn, jobs)")):
    s = open(p).read()
    assert s.count(fn) == 1
    s = s.replace(fn, "pool.imap(calm, [(fn, j) for j in jobs])")
    if p == "bare.py":
        a = "def check():\n"
        assert s.count(a) == 1
        s = s.replace(a, '''def calm(a):
    """One row, once the machine has room for it: a shared server, where others go first."""
    while os.getloadavg()[0] > float(os.environ.get("LOAD", "24")): time.sleep(20)
    return a[0](a[1])


''' + a).replace("import ctypes, os, subprocess, sys, tempfile\n", "import ctypes, os, subprocess, sys, tempfile, time\n")
    else:
        s = s.replace("from bare import ALL, K, MIX, N, arms, house, lib, sim", "from bare import ALL, K, MIX, N, arms, calm, house, lib, sim")
    open(p, "w").write(s)
