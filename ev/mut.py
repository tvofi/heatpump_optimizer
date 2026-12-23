#!/usr/bin/env python3
"""Reviewer's mutants (the reviewer's instrument, not the finder's). Each runs in its own copy of the
instrument tree; the committed gate check is run for the named class. rc 0 = SURVIVED."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
SRC = "/root/w/head"
C = "tools/audit/classes/"
P = C + "p11_write_record.py"
M = [  # name, class, file, old, new
 ("null-control-unmutated", "P11", P, None, None),
 ("p11-lambda-unread", "P11", P, "            return any(self.sends(key, c) for c, _ in _descend(n))", "            return False"),
 ("p11-untyped-nothing", "P11", P, "return {got} if got else self.by_name.get(f.attr, set())", "return {got} if got else set()"),
 ("p11-outside-callee-off", "P11", P, "return not (self._settled(key, n.func) or name_of(n) == \"partial\") and any(", "return False and any("),
 ("p11-unfollowed-off", "P11", P, "if id(n) in self.awaited and self.unfollowed(key, n.func):", "if False:"),
 ("p11-guard-any-if", "P11", P, "if self.value(par.test, par.lineno + 1) is (not on_true):", "if self.value(par.test, par.lineno + 1) is not None:"),
 ("p11-first-write-only", "P11", P, "loose = [w for w in writes if not guard.stops(w)]", "loose = [w for w in writes[:1] if not guard.stops(w)]"),
 ("p11-readonly-off", "P11", P, 'READ_ONLY_DOMAINS = {"weather"}', "READ_ONLY_DOMAINS = set()"),
 ("p11-early-exit-any", "P11", P, "if (got is True and _exits(st.body)) or (got is False and _exits(st.orelse)):", "if got is not None:"),
 ("ratchet-delivers-prod-guard", "P11", "custom_components/heatpump_optimizer/coordinator.py", "PROD", None),
]
def one(m):
    name, cls, f, old, new = m
    d = tempfile.mkdtemp(prefix="mut-", dir="/root/w")
    t = os.path.join(d, "t")
    shutil.copytree(SRC, t, ignore=shutil.ignore_patterns(".git", "node_modules", "golden"), symlinks=True)
    if old == "PROD":
        s = open(f"{t}/{f}").read()
        import re
        i = s.index("def _command_frequency"); j = s.index("delivers_to(", i)
        a = s.rindex("not ", i, j); depth = 0; k = j + len("delivers_to(") - 1
        while True:
            depth += {"(": 1, ")": -1}.get(s[k], 0); k += 1
            if not depth: break
        cut = s[a:k]; s = s[:a] + "False" + s[k:]; open(f"{t}/{f}", "w").write(s); note = f"replaced {cut!r}"
    elif old is None: note = "no edit"
    else:
        s = open(f"{t}/{f}").read(); n = s.count(old)
        if n != 1: shutil.rmtree(d); return f"BADMUT {name}: pattern count {n}"
        open(f"{t}/{f}", "w").write(s.replace(old, new)); note = "applied"
    r = subprocess.run([sys.executable, "tests/class_ratchet.py", *cls.split()], cwd=t, text=True, capture_output=True,
                       env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=900)
    shutil.rmtree(d)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "above" in l][:4]
    return f"{'SURVIVED' if r.returncode == 0 else 'KILLED  '} rc={r.returncode} {name} [{cls}] {note}\n    " + "\n    ".join(x[:260] for x in tail)
print("head 6ca319baea0f518493b35bff689ccec5170bcead")
with ThreadPoolExecutor(3) as ex:
    for out in ex.map(one, M): print(out, flush=True)
