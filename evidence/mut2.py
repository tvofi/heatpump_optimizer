# reviewer's driver: round-1 mutants re-anchored at efb26448, plus mutants on the repair's lines
import subprocess,sys,time,os
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
src=open(os.path.expanduser('~/prior/ev/mut.py')).read().split('q=Queue()')[0]
ns={}; exec(src,ns); C,R=ns['C'],ns['R']; M=[m for m in ns['M'] if m[0].split()[0] not in('C7','C8','C11','C12','R7','R8','R11')]
M+=[
("C7a helper dropped from ratchet_touched",C,'{_RATCHET_HELPER, CLASS_RATCHET_CONFIG} & changed','{CLASS_RATCHET_CONFIG} & changed'),
("C7b config dropped from ratchet_touched",C,'{_RATCHET_HELPER, CLASS_RATCHET_CONFIG} & changed','{_RATCHET_HELPER} & changed'),
("C8 unknown class passes",C,'            selected.append(cid)\n            continue\n        extra','            continue\n        extra'),
("C11 swallowed round read",C,'"dev/audit/rounds/*/D1/s3/out/*"),','),'),
("C12 enumerate.py read",C,'("pkg_py", "tools/audit/enumerate.py",','("pkg_py",'),
("N1 hastub off N-staleness",C,'"N-staleness": ("pkg_py", "tests/hastub/*")','"N-staleness": ("pkg_py",)'),
("N2 hastub off leaf-imports",C,'f"{_CLASS_PKG}/translations/*", "tests/hastub/*")','f"{_CLASS_PKG}/translations/*")'),
("N3 hastub off step-grid",C,'step_grid.py", "tests/hastub/*")','step_grid.py")'),
("N4 translations dropped",C,'f"{_CLASS_PKG}/translations/*", ',''),
("N5 manifest off P2",C,'"P2": ("pkg_py", _CLASS_MANIFEST)','"P2": ("pkg_py",)'),
("N6 manifest off solve-recompute",C,'"N-solve-recompute": ("pkg_py_r", _CLASS_MANIFEST)','"N-solve-recompute": ("pkg_py_r",)'),
("N7 ungated",C,'"step-replay", "selftest-scope", "class-ratchet")\n\n\ndef arm_runs','"step-replay", "selftest-scope")\n\n\ndef arm_runs'),
("N8 deps never missing",C,'return m[1] if m and m[1] in _RATCHET_DEPS else None','return None'),
("N9 any import is a dep",C,'m and m[1] in _RATCHET_DEPS','m'),
("N10 dep reported even when counted",C,'dep = _missing_dep(out) if got is None else None','dep = _missing_dep(out)'),
("N11 deleted config silent",C,'if CLASS_RATCHET_CONFIG in changed else []','if False else []'),
("N12 deleted config always refuses",C,'if CLASS_RATCHET_CONFIG in changed else []','if True else []'),
("N13 unavailable note dropped",C,'        notes += [f"CLASS RATCHET UNAVAILABLE {u}" for u in res["unavailable"]]\n',''),
("N14 hook ignores children",C,'elif ev == "subprocess.Popen" and isinstance(a[3], dict):','elif False:'),
("N15 unselected_reads empty",C,'if cid not in class_ratchet_select(classes, {p})','if False'),
("N16 no-read class silent",C,'for cid, (o, _d) in sorted(reads.items()) if not o]','for cid, (o, _d) in sorted(reads.items()) if False]'),
("N17 timeout reads as generic silent",C,'"timed out" if rc == -124 else','"x" if False else'),
("N18 class_reads_main always 0",C,'return 1 if miss else 2 if partial else 0','return 0'),
("N19 PYTHONPATH loses hastub",C,'str(root / "tests" / "hastub"), str(root / "custom_components")','str(root / "custom_components")'),
("R7 class_facts empty summary",R,'class_ratchet_at(root, touched, head=head)["summary"]','[]'),
("R8 class_facts empty digest",R,'"open_class_digest": open_class_digest_at(root, touched, head=head)','"open_class_digest": ""'),
("R16 gather drops class_facts",R,'        **class_facts(repo(), touched, head),\n',''),
("R17 handoff drops unavailable",R,'    cr_adv += [f"class-ratchet: {u}" for u in cr["unavailable"]]\n',''),
("R18 facts read worktree",R,'class_ratchet_at(root, touched, head=head)["summary"]','class_ratchet_at(root, touched)["summary"]'),
]
q=Queue(); [q.put(os.path.expanduser('~/'+w)) for w in ("wt2","wt3")]
cmd={R:[sys.executable,"-I",R,"--self-test"],C:[sys.executable,"-c","import sys,pathlib;sys.path[:0]=['tools/pr'];import ci_predict as c;sys.exit(1 if c.class_ratchet_self_test(pathlib.Path('.').resolve())+c.gated_arms_self_test() else 0)"]}
def go(m):
    n,f,a,b=m; w=q.get(); p=f"{w}/{f}"; s=open(p).read()
    try:
        if a is not None and s.count(a)!=1: return f"NOAPPLY({s.count(a)}) {n}"
        if a is not None: open(p,"w").write(s.replace(a,b))
        t=time.time(); r=subprocess.run(cmd[f],cwd=w,capture_output=True,text=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
        fl=[l.strip()[:140] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l or "Error" in l]
        return f"{'KILLED  ' if r.returncode else 'SURVIVED'} rc={r.returncode} {time.time()-t:.0f}s {n} :: {fl[:2]}"
    finally: open(p,"w").write(s); q.put(w)
M=[("BASE C unmutated",C,None,None),("BASE R unmutated",R,None,None)]+M
print("head efb26448b4d2bd5c1014af05bff99dddcd98371f",len(M)-2,"mutants",flush=True)
with ThreadPoolExecutor(2) as ex:
    for l in ex.map(go,M): print(l,flush=True)
print("DONE")
