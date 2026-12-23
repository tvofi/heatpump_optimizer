import subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
C="tools/pr/ci_predict.py"; R="tools/audit/seat/review_packet.py"
M=[
("C1 arm wiring removed",C,'        ("class-ratchet", lambda: class_ratchet_preds(root, diff_all, notes)),\n',''),
("C2 diff_all->changed",C,'class_ratchet_preds(root, diff_all, notes)','class_ratchet_preds(root, changed, notes)'),
("C3 got>rec+1",C,'        elif got > rec:','        elif got > rec + 1:'),
("C4 drop branch dead",C,'        elif got < rec:','        elif False:'),
("C5 seam mismatch branch dead",C,'elif entry.get("seam") and n_seams != got:','elif False:'),
("C6 missing enumerator not silent",C,'elif not (root / entry["enumerator"]).is_file():','elif False:'),
("C7 ratchet_touched dead",C,'ratchet_touched = _RATCHET_HELPER in changed','ratchet_touched = False'),
("C8 unknown class passes",C,'            selected.append(cid)\n            continue\n        extra','            continue\n        extra'),
("C9 timeout returns ok text",C,'return f"timed out after {timeout_s}s", -124','return "open=0 seams=0", -124'),
("C10 repairs hint removed",C,'if any(j == "fast" and l.startswith("CLASS RATCHET ")','if False and any(j == "fast" and l.startswith("CLASS RATCHET ")'),
("C11 swallowed-failure round read dropped",C,'"dev/audit/rounds/*/D1/s3/out/*"),','),'),
("C12 enumerate.py read dropped",C,'"tools/audit/enumerate.py",\n','\n'),
("C13 pkg_py recursion",C,'and "/" not in path[len(_CLASS_PKG) + 1:])',')'),
("R1 handoff refusals not passed",R,'base, cr["refusals"])','base)'),
("R2 drops advisory removed",R,'for x in hot_adv + roster_adv + cr_adv:','for x in hot_adv + roster_adv:'),
("R3 archive path bypassed",R,'    if _head_matches_worktree(root, head):\n        return cp','    if True:\n        return cp'),
("R4 digest head bypassed",R,'    if not _head_matches_worktree(root, head):\n        r = sub','    if False:\n        r = sub'),
("R5 build omits summary",R,'*(facts.get("class_ratchet") or ["none (0 diff-selected classes)"]), "",','"none (0 diff-selected classes)", "",'),
("R6 build omits digest",R,'        *([facts["open_class_digest"].rstrip("\\n"), ""] if facts.get("open_class_digest") else []),\n',''),
("R7 gather drops summary",R,'"class_ratchet": cr["summary"],','"class_ratchet": [],'),
("R8 gather drops digest",R,'"open_class_digest": oc_digest,','"open_class_digest": "",'),
("R9 status filter",R,'or entry.get("status") != "open"',''),
("R10 kind filter",R,'entry.get("kind") != "production" or ',''),
("R11 final cap",R,'return _trim_utf8("\\n".join(lines), max_bytes)','return "\\n".join(lines)'),
("R12 budget break",R,'if budget_rem <= len(prefix.encode("utf-8")):','if False:'),
("R13 hit first",R,'rows.append((not hit,','rows.append((False,'),
("R14 __init__ exclusion",R,'if Path(p).name != "__init__.py"',''),
("R15 cr_refusals spelled out",R,'    out += [f"class-ratchet: {r}" for r in (cr_refusals or ())]\n',''),
]
q=Queue(); [q.put(w) for w in("wt2","wt3","wt4")]
cmd={R:[sys.executable,"-I",R,"--self-test"],C:[sys.executable,"-c","import sys,pathlib;sys.path[:0]=['tools/pr'];import ci_predict as c;sys.exit(1 if c.class_ratchet_self_test(pathlib.Path('.').resolve()) else 0)"]}
def go(m):
    n,f,a,b=m; w=q.get(); p=f"{w}/{f}"; src=open(p).read()
    try:
        if src.count(a)!=1: return f"NOAPPLY({src.count(a)}) {n}"
        open(p,"w").write(src.replace(a,b))
        r=subprocess.run(cmd[f],cwd=w,capture_output=True,text=True,env={**__import__('os').environ,"PYTHONDONTWRITEBYTECODE":"1"})
        o=r.stdout+r.stderr
        fl=[l.strip()[:130] for l in o.splitlines() if "FAIL" in l or "Error" in l]
        return f"{'KILLED  ' if r.returncode else 'SURVIVED'} rc={r.returncode} {n} :: {fl[:2]}"
    finally: open(p,"w").write(src); q.put(w)
t=time.time()
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(go,M): print(l,flush=True)
print("secs",round(time.time()-t))
