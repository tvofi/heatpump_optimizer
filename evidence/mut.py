import subprocess,sys,pathlib
R=pathlib.Path.home()/"wt"
M=[("tests/case_select.py","units = {closure.unit_of(f) for f in changed}","units = set(changed)","unit_of dropped"),
("tests/case_select.py","        return run(script, None, note=p[\"reason\"])","        return 0","sampled FULL path runs nothing"),
("tests/case_select.py","    return run(script, set(p[\"rules\"]), note=note)","    return run(script, set(), note=note)","sampled scoped path runs no span"),
("tests/case_select.py","    for i in _closure_star(set(rules), feeds) - set(rules):","    for i in _closure_star(set(), feeds) - set(rules):","forward star from empty"),
("tests/case_select.py","if not changed:\n","if False:\n","no-changed-files arm"),
("tests/case_select.py","    if not spans:\n        return full","    if False:\n        return full","no-spans arm"),
("tests/case_select.py",'needs = {s.id: (sn.get(s.id, set()) | set(e["spans"].get(s.id, {}).get("needs", ()))) & set(ids)','needs = {s.id: (set(e["spans"].get(s.id, {}).get("needs", ()))) & set(ids)',"static needs dropped"),
("tests/run.sh",'[ "$GATE_SCOPE" = auto ] && [ "$#" -eq 2 ] || return 1','[ "$GATE_SCOPE" = auto ] || return 1',"argc test dropped"),
("tests/run.sh",'    case "$2" in tests/features.py|tests/entities.py) return 0 ;; esac','    return 0',"script filter dropped"),
("tests/run.sh",'      tests/case_select.py) ;;\n','',"scope_script skip dropped"),
]
for f,a,b,n in M:
    p=R/f;o=p.read_text()
    if o.count(a)!=1: print("REFUSED",n,o.count(a));continue
    p.write_text(o.replace(a,b))
    try:
        r1=subprocess.run([sys.executable,"tests/case_select.py","--self-test"],cwd=R,capture_output=True,text=True)
        r2=subprocess.run([sys.executable,"dev/audit/harnesses/ci3885_sampling.py","routes"],cwd=R,capture_output=True,text=True)
        fails=[l.strip()[:110] for l in r1.stdout.splitlines() if l.startswith("  FAIL")]
        print(("KILLED  " if (r1.returncode or r2.returncode) else "SURVIVED"),n,"| selftest rc",r1.returncode,fails[:1],"| routes rc",r2.returncode, r2.stdout.strip().splitlines()[-1][:100] if r2.stdout.strip() else r2.stderr[-200:])
    finally: p.write_text(o)
