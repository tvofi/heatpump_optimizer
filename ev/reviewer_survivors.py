import subprocess,os,re
H=os.environ['HOME'];ns={}
t=open(f'{H}/mutants.py').read(); M=eval(t[t.index('M={')+2:t.index('\n}\n')+2]); C='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
src=open(f'{H}/mut/{C}').read()
p=open(f'{H}/mut/tests/pv_probe2.mjs').read().replace('raw keys: ${','flow: ${((h.match(/class="pv-balance[\\s\\S]*?<\\/div>/)||[h.slice(h.indexOf("</svg>"))])[0]).replace(/<[^>]+>/g," ").replace(/\\s+/g," ").slice(0,160)}\\n   raw keys: ${')
from concurrent.futures import ThreadPoolExecutor
def go(n):
    d=f'{H}/m/s-{n}'; subprocess.run(['cp','-al',f'{H}/mut',d],check=True); os.unlink(f'{d}/{C}')
    open(f'{d}/{C}','w').write(src if n=='control' else src.replace(*M[n])); open(f'{d}/tests/pv_s.mjs','w').write(p)
    o=subprocess.run(['node','tests/pv_s.mjs'],cwd=d,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH='tests/hastub:custom_components',HPO_PLANDATA='/tmp/plandata-46e9a312b8a5.json')).stdout
    return n,{b.split('\n')[0]:b for b in o.split('PROBE ')[1:]}
with ThreadPoolExecutor(2) as e: R=dict(e.map(go,['control','dhw-guard-dropped','signed-meter-run','signed-meter-flow']))
for n in list(R)[1:]:
    for k,b in R['control'].items():
        if R[n][k]!=b: print(f'## {n}: drawn differently in "{k}"\nhead:\n{b}mutant:\n{R[n][k]}')
