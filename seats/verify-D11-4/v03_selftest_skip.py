"""v03_selftest_skip.py (D11-s3-03). METRIC: gated self-test steps that exit 0 when every program they start keeps its whole production
behaviour and only its self-test entry (argv holding self-test/selftest, or a *_mutants/sweep/selftest file) returns at once, silently.
RUN: $HOME/venv-ci/bin/python3 v03_selftest_skip.py CLONES_DIR (w1..wN). Second arm `zero`: the entry prints "0 checks, 0 failed".
EXPECTED 41 printed (40 on a slow box): owner-only-channel has no self-test argument, runs in full and is not blind; 40 are.
NULL: the same steps whose text holds a grep. Also: selftest_wiring.py --check on a tree with all blind programs so edited."""
import json, queue, threading
from common import *
import inventory as inv
S=inv.governance_steps()
progs=lambda r: sorted(p for p in set(re.findall(r'(?<![\w/.])((?:tools|tests|dev|\.claude)/[\w./-]+\.(?:py|sh|mjs))',r)) if os.path.exists(R+'/'+p))
BG={'prepr':'tools/pr/prepr.sh','beatd':'tools/audit/seat/beatd.py','open-pr':'tools/audit/seat/open_pr.sh','pr-args':'tools/audit/seat/pr_args.sh','update-pr':'tools/audit/seat/update_pr.sh'}
def skip(src,p,say):
    always=bool(re.search(r'mutants|selftest|sweep',os.path.basename(p))); L=src.split('\n'); i=1 if L[0].startswith('#!') else 0
    if p.endswith('.sh'): new=(f'case " $* " in *self-test*|*selftest*) {"echo "+chr(39)+say+chr(39)+"; " if say else ""}exit 0;; esac' if not always else f'{"echo "+chr(39)+say+chr(39)+"; " if say else ""}exit 0')
    elif p.endswith('.py'):
        new='import sys as _s\nif '+('True' if always else 'any("self-test" in a or "selftest" in a for a in _s.argv)')+': '+(f'print({say!r}); ' if say else '')+'_s.exit(0)'
        import ast  # after the docstring and any __future__ import, so the program's __doc__ stays
        T=ast.parse(src).body; k=0
        for n in T:
            if (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant)) or (isinstance(n,ast.ImportFrom) and n.module=='__future__'): k=n.end_lineno
            else: break
        k=max(k,i); return '\n'.join(L[:k]+[new]+L[k:])
    else: new='if ('+('true' if always else 'process.argv.some((a) => /self-?test/.test(a))')+') { '+(f'console.log({say!r}); ' if say else '')+'process.exit(0) }'
    return '\n'.join(L[:i]+[new]+L[i:])
def work(cl,say):
    Q=queue.Queue(); out={}; [Q.put(x) for x in S.items()]
    def w(c):
        while True:
            try: i,(r,_)=Q.get_nowait()
            except queue.Empty: return
            m=re.search(r'bg_wait ([\w-]+)',r); ps=[BG[m.group(1)]] if m else progs(r); reset(c)
            for p in ps: s=open(f'{c}/{p}').read(); open(f'{c}/{p}','w').write(skip(s,p,say))
            pre='mkdir -p "$RUNNER_TEMP/bg"; printf "bg_wait() { return 0; }\\n" > "$RUNNER_TEMP/bg/lib.sh"; ' if m else ''
            q=sbx(c,100,'bash','-e','-o','pipefail','-c',pre+r); out[i]=(q.returncode,ps,'grep' in r,(q.stdout+q.stderr)[-200:])
    T=[threading.Thread(target=w,args=(c,)) for c in cl]; [t.start() for t in T]; [t.join() for t in T]; return out
if __name__=='__main__':
    cl=[sys.argv[1]+'/'+d for d in sorted(os.listdir(sys.argv[1]))]
    for arm,say in (('silent',''),('zero','self-test: 0 checks, 0 failed')):
        o=work(cl,say); b={i for i,v in o.items() if v[0]==0}; print(arm,'blind',len(b),'with grep',sum(o[i][2] for i in b),'timeouts',[i for i,v in o.items() if v[0]==124])
        print(f'RESULT blind_{arm}={len(b)} count of {len(o)}')
        if arm=='silent': keep=b; json.dump({i:o[i][1] for i in sorted(b)},open(os.path.expanduser('~/work/blind.json'),'w'))
    c=cl[0]; reset(c)
    base=sbx(c,100,'python3','-I','tools/audit/seat/selftest_wiring.py','--check')
    for p in {p for i in keep for p in o[i][1]}: s=open(f'{c}/{p}').read(); open(f'{c}/{p}','w').write(skip(s,p,''))
    q=sbx(c,100,'python3','-I','tools/audit/seat/selftest_wiring.py','--check'); print('check-wiring: unedited rc',base.returncode,'edited rc',q.returncode,(q.stdout+q.stderr)[-300:]); tail()
