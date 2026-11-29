import subprocess,sys,pathlib
R=pathlib.Path.home()/"wt"
M=[("tests/run.sh",'[ "$GATE_SCOPE" = auto ] && [ "$#" -eq 2 ] || return 1','[ "$GATE_SCOPE" = auto ] || return 1',"argc test dropped"),
("tests/run.sh",'  case "$2" in tests/features.py|tests/entities.py) return 0 ;; esac\n  return 1','  return 0',"script filter dropped"),
("tests/run.sh",'      tests/case_select.py) ;;\n','',"scope_script skip dropped"),
("tests/run.sh",'    run_always "$1" tests/case_select.py run "$2" --sample','    run_always "$@"',"routing never samples"),
]
for f,a,b,n in M:
    p=R/f;o=p.read_text()
    if o.count(a)!=1: print("REFUSED",n,o.count(a));continue
    p.write_text(o.replace(a,b))
    try:
        r2=subprocess.run([sys.executable,"dev/audit/harnesses/ci3885_sampling.py","routes"],cwd=R,capture_output=True,text=True)
        tree=[l for l in r2.stdout.splitlines() if l.startswith("ROUTES at the tree")]
        print(n,"|",(tree[0][:230] if tree else r2.stdout[-300:]+r2.stderr[-300:]))
    finally: p.write_text(o)
