"""One run per tool: every refusal site writes its line to a file before it refuses, so one self-test run lists the sites it drives.
run: CLONE=<clone> VENV=<venv> python3 reach.py <tool>...   metric: driven sites / sites, per tool"""
import sys,os,re,json,subprocess,tempfile,shutil,concurrent.futures as cf
from pathlib import Path
S=os.environ['S']; sys.path.insert(0,S)
import refusal_live as R, refusal_sites as RS
C=os.environ['CLONE']
def inst(f):
    src=Path(C,f).read_text(); L=src.splitlines(keepends=True)
    st=[x for x in RS.sites(f'{C}/{f}') if not x[3]]; lines=sorted({x[0] for x in st},reverse=True)
    if f.endswith('.py'):
        import ast
        at={}
        for n in ast.walk(ast.parse(src)):
            if isinstance(n,ast.stmt) and n.lineno in lines and not isinstance(n,(ast.If,ast.For,ast.While,ast.With,ast.Try,ast.FunctionDef)): at[n.lineno]=max(at.get(n.lineno,0),n.col_offset)
        for ln in lines:
            b=L[ln-1].encode(); c=at[ln]
            L[ln-1]=(b[:c]+f"open('/tmp/reach.log','a').write('{ln}\\n'); ".encode()+b[c:]).decode()
    else:
        for ln in lines:
            L[ln-1]=re.sub(r"\b(exit|return) ([1-9]\d*)\b",lambda m:f"{{ echo {ln} >> /tmp/reach.log; {m[1]} {m[2]}; }}",L[ln-1],count=1)
    return st,"".join(L)
def one(f):
    st,t=inst(f); d=tempfile.mkdtemp(); p=Path(d,f); p.parent.mkdir(parents=True); p.write_text(t); shutil.copymode(Path(C,f),p)
    r=subprocess.run(["bash",f"{S}/box.sh",d,"400","bash","-c",'"$@" >/tmp/o 2>&1; rc=$?; echo "RC=$rc"; tail -c 200 /tmp/o | sed "s/^/#/"; sort -un /tmp/reach.log',"_",*R.control(f)],capture_output=True,text=True,env=os.environ)
    shutil.rmtree(d); out=r.stdout
    hit={int(x) for x in out.split() if x.isdigit()}
    return f,[(x[0],x[1],x[0] in hit) for x in st],re.search(r'RC=(\d+)',out)[1] if 'RC=' in out else out+r.stderr[-300:],out
if __name__=="__main__":
    res={}
    with cf.ThreadPoolExecutor(4) as ex:
        for f,s,rc,o in ex.map(one,sys.argv[1:]):
            print(f"rc={rc} driven={sum(x[2] for x in s)}/{len(s)} {f}",'' if rc=='0' else o[-300:],flush=True); res[f]=s
    json.dump(res,open(os.environ['HOME']+'/reach-%d.json'%os.getpid(),'w'))
