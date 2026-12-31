import subprocess as sp,shutil,os,re,json
h='56484e2df4'; o=f'BOX/eq/{h}/'; w=f'BOX/eq/wt-{h}'; X='class_ratchet.py.json'; out={}
S=lambda c:sp.run(c,shell=True,cwd=w,capture_output=True,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'})
for a in('wholeA','wholeB','joined'):
    t=S(f'git checkout -q HEAD -- tests; git checkout -q HEAD~1 -- tests/closure.py; python3 -u tests/closure.py check --in-dir {o}{a} --partial').stdout
    print(a,'with class_ratchet:',[l.strip()[:120] for l in t.splitlines() if l.startswith('UNDER-SCOPED')])
    d=o+a+'-f'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(o+a,d); os.remove(d+'/'+X)
    c=S(f'python3 -u tests/closure.py check --in-dir {d} --partial'); m=S(f'python3 tests/closure.py merge --partial --in-dir {d}'); out[a]=(c.returncode,c.stdout+c.stderr,m.returncode,open(w+'/tests/closures.json').read())
S('git checkout -q HEAD -- tests'); n=len([f for f in os.listdir(o+'joined-f') if f.endswith('.json')])
for b in('wholeB','joined'): x,y=out['wholeA'],out[b]; print(f'{h} without class_ratchet.py ({n} scripts): wholeA vs {b}: check rc {x[0]} {y[0]} same text {x[1]==y[1]}; merge rc {x[2]} {y[2]}; closures.json bytes same {x[3]==y[3]}; UNDER-SCOPED {x[1].count("UNDER-SCOPED:")}')
print([l[:150] for l in out['wholeA'][1].splitlines() if 'UNDER-SCOPED' in l][:3])
