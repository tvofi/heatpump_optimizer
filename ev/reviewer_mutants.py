"""Targeted card mutants at one head: run_mut.py <head tree> <prev tree> <plandata> <outdir>; each in a hardlinked copy."""
import subprocess,os,shutil,re,sys
from concurrent.futures import ThreadPoolExecutor
HEAD,PREV,PD,OUT=sys.argv[1:]
C='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
src=open(f'{HEAD}/{C}').read()
M={
'control':None,'previous-card-839de51d':'OLD',
'dhw-guard-dropped':('cooling: coolingMode && hp === true && !dhw','cooling: coolingMode && hp === true'),
'signed-meter-run':(' || (coolingMode && (heat || 0) < 0)',''),
'signed-meter-flow':('run.cooling && meterQ !== null ? Math.abs(meterQ) : meterQ','meterQ'),
'cop-heat-guard-dropped':(': heat !== null ? null : flows.run.hp',': flows.run.hp'),
'cop-unknown-heat-guard-dropped':(': out.kw !== null ? "process.no_heat" : null;',': "process.no_heat";'),
'cop-null-why-drawn':('return expected && why ?','return expected ?'),
}
def go(n):
    d=f'{OUT}/m-{n}'; subprocess.run(['cp','-al',HEAD,d],check=True); os.unlink(f'{d}/{C}')
    m=M[n]
    if m=='OLD': t=open(f'{PREV}/{C}').read()
    elif m:
        assert src.count(m[0])==1,(n,src.count(m[0])); t=src.replace(*m)
    else: t=src
    open(f'{d}/{C}','w').write(t)
    r=subprocess.run(['node','tests/pv_only.mjs'],cwd=d,env=dict(os.environ,PYTHONPATH='tests/hastub:custom_components',HPO_PLANDATA=PD),capture_output=True,text=True)
    o=r.stdout+r.stderr; f=[l.strip()[:420] for l in o.split('\n') if re.search(r'\bFAIL|Error:',l)]
    print(f'{n}: ok={o.count("  ok ")} red={len(f)} rc={r.returncode}\n'+''.join(f'    {x}\n' for x in f),flush=True); shutil.rmtree(d)
with ThreadPoolExecutor(3) as p: list(p.map(go,M))
