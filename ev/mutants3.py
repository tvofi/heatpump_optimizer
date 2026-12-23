"""Reviewer's mutants of the round-3 predicates; each runs operation_runner.self_test() on a private copy."""
import subprocess,sys,shutil,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
T=Path(sys.argv[1]); F="tools/audit/operation_runner.py"; src=(T/F).read_text()
M={"null":("def _cycles(pkg","def _cycles(pkg"),
"off-ignored":('given.get("off") is not False','True'),
"stale-ignored":('any(given.get("stale") is not False for given in on_stale)','bool(on_stale)'),
"stale-needs-true":('given.get("stale") is not False for given','given.get("stale") is True for given'),
"off-needs-true":('given.get("off") is not False','given.get("off") is True'),
"all-when-stale-never":('any(given.get("off") is True for given in on_stale)','False'),
"all-when-stale-undecided":('any(given.get("off") is True for given in on_stale)','any(given.get("off") is not False for given in on_stale)'),
"mode-change-unread":('releasing["async_mode_change"] &= _enters_off(pkg)','pass'),
"mode-old-unread":("new in (off, _UNKNOWN) and old != off","new in (off, _UNKNOWN)"),
"mode-unknown-refused":("new in (off, _UNKNOWN) and","new == off and"),
"restore-own-calls":("if caller[0] != pkg.restore] if fn","] if fn"),
"global-rebind-ignored":(" or name in self.rebound[mod]:",":"),
"nonlocal-ignored":("if isinstance(node, _FUNCS) and expr.id in self.untracked((fn[0], scope)):","if False:"),
"local-shadow-ignored":("                if binds:\n                    one = depth < 8","                if False:\n                    one = depth < 8"),
"multi-binding-accepted":("one = depth < 8 and len(binds) == 1 and","one = depth < 8 and"),
"defaults-dropped":("out.append((caller, {**fixed, **truths} if readable else {}))","out.append((caller, truths if readable else {}))"),
"starred-read":("readable = call is not None and not any(isinstance(a, ast.Starred) for a in call.args)","readable = call is not None"),
"kwargs-read":(" and all(k.arg for k in call.keywords)\n            given = dict(zip(pos, call.args))","\n            given = dict(zip(pos, call.args))"),
"skipped-call-counts":("if walk and call is not None and id(call.func) in walk.skip:","if False:"),
"callers-env-dropped":("if inner and self.calls[caller] and depth < 4 else [{}]","if False else [{}]"),
"lambda-shadow":("self.expr(node.body, {**env, **dict.fromkeys(a.arg for a in ast.walk(node.args) if isinstance(a, ast.arg))})","self.expr(node.body, env)"),
"comp-shadow":("env = {**env, **dict.fromkeys(_stored_names(*(g.target for g in node.generators)))}","pass"),
"name-module-truth":("return env[node.id] if node.id in env else self.flow.pkg.truth(self.fn, node)","return env.get(node.id)"),
"attr-truth":("        if isinstance(node, ast.Attribute):\n            return self.flow.pkg.truth(self.fn, node)\n",""),
"walk-env-dropped":("{k: v for k, v in env.items() if k not in walk.untracked}","{}"),
"walk-untracked-kept":("{k: v for k, v in env.items() if k not in walk.untracked}","dict(env)"),
"stale-world-none":("_cycles(pkg, True) if fn not in stopped","_cycles(pkg, None) if fn not in stopped"),
"stopped-ignored":("_cycles(pkg, True) if fn not in stopped","_cycles(pkg, True)"),
"releases-all-dropped":('releases_on_stale=holds["restores_all_when_stale"] or bool(','releases_on_stale=bool('),
"rooted-ignored":("        releasing[name] &= reached\n","        pass\n"),
"depth-1":("and depth < 4 else [{}]","and depth < 1 else [{}]"),
"self-offset":('if self.enclosing_class(fn) and pos[:1] == ["self"]:\n            pos = pos[1:]','if False:\n            pos = pos[1:]'),
}
def one(n):
    a,b=M[n]
    if src.count(a)!=1: return n,f"ANCHOR x{src.count(a)}"
    d=Path(tempfile.mkdtemp(dir=sys.argv[2])); shutil.copytree(T/"tools/audit",d/"tools/audit",ignore=shutil.ignore_patterns("__pycache__","archscore"))
    (d/F).write_text(src.replace(a,b))
    try:
        r=subprocess.run([sys.executable,"-I","-c",f"import sys;sys.path.insert(0,{str(d/'tools/audit')!r})\nimport operation_runner as o\nn,f=o.self_test();print(len(f),*f[:2],sep=' ## ')"],capture_output=True,text=True,timeout=90)
        out=r.stdout.strip() if r.returncode==0 else "CRASH "+r.stderr.strip().splitlines()[-1]
    except subprocess.TimeoutExpired: out="TIMEOUT"
    shutil.rmtree(d); return n,("SURVIVED" if out.startswith("0") else "KILLED")+" "+out[:230].replace("\n"," ")
with ThreadPoolExecutor(4) as ex:
    for n,o in ex.map(one,M): print(n,o,flush=True)
