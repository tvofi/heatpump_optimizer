import subprocess, sys, pathlib, os
os.environ["PYTHONPATH"]="tests/hastub"
M=[
 ("A retire loop dropped","tests/closure.py","    if retire:\n        for script in set(recorded_table(table)) - set(entries):","    if False:\n        for script in set(recorded_table(table)) - set(entries):","python3 tests/closure.py selftest"),
 ("B migrate overwrites existing","tests/closure.py","if k not in have and isinstance(v, dict)}","if isinstance(v, dict)}","python3 tests/closure.py selftest"),
 ("C layout_errors accepts legacy","tests/closure.py",'    if "recorded" in payload:\n        errs.append(','    if False:\n        errs.append(',"python3 tests/closure.py selftest"),
 ("D partial merge drops rewritten write","tests/closure.py","        write_recorded(out, rewritten)\n","        pass\n","python3 tests/closure.py selftest"),
 ("E unchanged file still rewritten","tests/closure.py","if not f.is_file() or f.read_text() != text:","if True:","python3 tests/closure.py selftest"),
 ("F ledger numbers_rule ignores dirs","tools/merge/ledger_merge.py","        if pathname.startswith(d):\n            return rule","        if False:\n            return rule","python3 tools/merge/ledger_merge.py --self-test"),
 ("G gitattributes_error ignores dirs","tools/merge/ledger_merge.py","(set(LEDGERS) | {_DIR_PATTERN.format(d) for d in LEDGER_DIRS})","set(LEDGERS)","python3 tools/merge/ledger_merge.py --self-test"),
 ("H recorded_table_at returns {}","tests/closure.py","        pairs.append((rel[len(RECORDED_REL):], got.stdout))","        pass","python3 tests/closure.py selftest"),
 ("I autofix change detection ignores recordings","tests/closure.py","if new == prev and recorded_table(CLOSURES) == prev_recorded:","if new == prev:","python3 tests/closure.py selftest"),
 ("J lane plan reads none","tests/closure.py","    recorded = recorded_table()\n","    recorded = {}\n","python3 tests/closure.py selftest"),
]
for name,f,a,b,cmd in M:
    p=pathlib.Path(f); t=p.read_text()
    n=t.count(a)
    if n!=1: print(f"{name}: anchor count {n}, SKIP"); continue
    p.write_text(t.replace(a,b))
    try:
        r=subprocess.run(cmd,shell=True,capture_output=True,text=True,timeout=900)
        fails=[l.strip() for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l or "Error" in l][:2]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {fails}")
    finally:
        p.write_text(t)
