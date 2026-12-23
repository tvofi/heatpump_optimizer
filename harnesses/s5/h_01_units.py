#!/usr/bin/env python3
"""The 11 units of D5-s5-01 driven on the real module. argv[1]: tree root; argv[2]: scratch dir.
Metric: per claim, the observed behaviour that decides the quoted unit text."""
import importlib.util, os, subprocess, sys, tempfile, inspect
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); tool = root / "tools/audit/seat/mutant_run.py"; scr = sys.argv[2]
spec = importlib.util.spec_from_file_location("mr", tool); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src = " ".join(tool.read_text().split())
def has(q): return " ".join(q.split()) in src
def out(k, q, v): print(f"{k}\tquote_present={has(q)}\t{v}")
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
def repo(base, head, rename=False):
    d = tempfile.mkdtemp(dir=scr)
    g = lambda *a: subprocess.run(["git","-c","user.name=t","-c","user.email=t@example.invalid",*a], cwd=d, capture_output=True, text=True, check=True).stdout
    g("init","-q")
    for f,t in base.items(): Path(d,f).write_text(t)
    g("add","-A"); g("commit","-qm","b"); b=g("rev-parse","HEAD").strip()
    if rename: g("mv","mod.py","mod2.py")
    for f,t in head.items(): Path(d,f).write_text(t)
    g("add","-A"); g("commit","-qm","h")
    return d,b,g
def cli(d,*a): return subprocess.run([sys.executable,str(tool),"--root",d,*a],capture_output=True,text=True,env=ENV)

# line-2 docstring
d,b,g = repo({"mod.py":"X = 1\n"},{"mod.py":"X = 1\nY = 2\n"})
Path(d,"s.json").write_text('[{"name":"a","file":"mod.py","old":"X = 1","new":"X = 9"}]')
r = cli(d,"--spec",str(Path(d,"s.json")),"--cmd",sys.executable+" -c 'raise SystemExit(1)'")
out("2a_KILLED_NULL","as KILLED NULL is",f"red null rc={r.returncode} out={r.stdout.strip()[:60]!r}; 'KILLED NULL' emitted by a print: {any('KILLED NULL' in l and 'print' in l for l in tool.read_text().splitlines())}")
out("2b_elif","`if cond:` / `elif cond:` becomes `if False:`",list(m.mutate_line("    elif x:")))
out("2c_float","(n to n+1, 0.0 to 1.0)",list(m.mutate_line("x = 2.5")))
q="none for a comment-, whitespace- or docstring-only change"
for k,(o,n) in {"spacing":("x = 1+y\n","x = 1 + y\n"),"string":('x = "ab"\n','x = "cd"\n')}.items():
    d,b,g=repo({"mod.py":o},{"mod.py":n}); r=cli(d,"--diff",b+"...HEAD","--list")
    out("2d_revert_"+k,q,r.stdout.strip().split("\n"))
body="".join(f"v{i} = {i}\n" for i in range(20))
d,b,g=repo({"mod.py":body},{"mod2.py":body.replace("v3 = 3","v3 = 33")},rename=True)
r=cli(d,"--diff",b+"...HEAD","--list")
out("2e_rename","reads the ADDED lines of the Python files the three-dot diff touches",f"--list={r.stdout.strip()!r} rc={r.returncode} status={g('diff','--name-status',b+'...HEAD').strip()!r}")

# 268
calls=[0]; keep=(m.family,os.kill)
def fam(*a,**k): calls[0]+=1; return [999999]
m.family=fam; os.kill=lambda *a:None
try: m._kill_family(999999,"tok")
except Exception as e: print("err",e)
m.family,os.kill=keep
out("268_until_none","until none is left",f"family() calls={calls[0]} then returned with a member listed")
# 284
rc_int=m.run_cmd([sys.executable,"-c","import os,signal;signal.signal(2,signal.SIG_DFL);os.kill(os.getpid(),2)"],Path(scr),20)
rc_hup=m.run_cmd([sys.executable,"-c","import os,signal;os.kill(os.getpid(),1)"],Path(scr),20)
out("284_signal","FORKCAP_RC (-2) is the session holding more than FORKCAP[0] processes",f"SIGINT death rc={rc_int} SIGHUP death rc={rc_hup} FORKCAP_RC={m.FORKCAP_RC} TIMEOUT_RC={m.TIMEOUT_RC}")
# 345
hits=subprocess.run(["grep","-rlI","MUTANT_RUN_TIMEOUT_S",str(root)],capture_output=True,text=True).stdout.split()
out("345_overlay","MUTANT_RUN_TIMEOUT_S, the overlay's",f"files naming the var: {[os.path.relpath(h,root) for h in hits if 'audit/rounds' not in h]}; env honoured={(os.environ.update(MUTANT_RUN_TIMEOUT_S='9') or m.Bound(['true'],root,None).given)}")
os.environ.pop("MUTANT_RUN_TIMEOUT_S",None)
# 496
d,b,g=repo({"mod.py":"x = 1\n"},{"mod.py":"x = 2\n"})
out("496_tuple","Yield (file, head line numbers added, base texts removed) per -U0 hunk",next(m._hunks(Path(d),b+"...HEAD")))
# 589
p=Path(scr,"mn.py"); p.write_text("if 1:\n    def inif(): pass\n    A = 1\ntry:\n    import inTry\nexcept Exception:\n    pass\nL = [q for q in ()]\n")
out("589_names","The names a module defines at its top level",sorted(m._module_names(p)))
# 606
t=Path(scr,"gn"); (t/"pkg").mkdir(parents=True,exist_ok=True); (t/"pkg/mod.py").write_text("K = 1\n"); (t/"mod.py").write_text("K = 1\n")
out("606_plain_import","`module.attr` names in a base line whose module the head file imports from the tree",
    {"from":m.gone_names("pkg/u.py","x = mod.gone","from . import mod\n",t),"plain":m.gone_names("u.py","x = mod.gone","import mod\n",t),"as":m.gone_names("u.py","x = z.gone","import mod as z\n",t)})
# 788
d,b,g=repo({"mod.py":"x = 1\n","t.py":""},{"mod.py":"x = 2\n"}); Path(d,"untracked.py").write_text("")
out("788_tracked","The tracked files the killing command names",m.cmd_scripts(["python3","t.py","untracked.py"],Path(d)))
# 799
d,b,g=repo({"mod.py":"a = 0\n"},{"mod.py":"a = 1\nb = 2\nc = 3\n"})
r=m.probe_mutants(b+"...HEAD",Path(d),Path(d),[{"name":"n","file":"mod.py","old":"a = 1\nb = 2\n","new":"a = 9\nb = 2\n"}],[])
out("799_edited_lines","head lines the mutant edits",f"reported={sorted(r[0][3])} actually edited=[1]")
# 681
d,b,g=repo({"mod.py":""},{"mod.py":"a = 1\nb = 2\n"})
out("681_order","stable: file and line order within each rank",[(x[1],x[2]) for x in m.diff_mutants(Path(d),b+"...HEAD",Path(d))])
