import subprocess,os,shutil,re,json,sys
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME'];C='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
src=open(f'{H}/mut/{C}').read()
M={
'control':None,
'old-card-5f34c4dd35':'OLD',
'mode-never-read':('return words.includes(read.str("heat_pump_mode_entity")','return false && words.includes(read.str("heat_pump_mode_entity")'),
'silent-as-empty':('keys.some(read.present) ? "process.no_reading"','false ? "process.no_reading"'),
'tap-width-dropped':('Math.max(x, tapsEnd, ...labels','Math.max(x, ...labels'),
'cabinet-electric':('const { kw } = processOutput(plant, flows, read);','const kw = processKw(read, "heat_pump_power_entity");'),
'cop-any-heat':('processPositive(out.kw);\n','out.kw;\n'),
'cop-while-cooling':('const heat = flows.run.cooling ? null : processPositive(out.kw)','const heat = processPositive(out.kw)'),
'gauge-top':('val: processTankMean(st.top, st.bottom)','val: st.top'),
'danish-set':('    "process.label_set": "indstillet",\n',''),
'valve-mode-room':('G.pad + Math.max(0, ...sideText)','G.pad'),
'dhw-guard-dropped':('cooling: coolingMode && hp === true && !dhw','cooling: coolingMode && hp === true'),
'signed-meter-run':(' || (coolingMode && (heat || 0) < 0)',''),
'signed-meter-flow':('run.cooling && meterQ !== null ? Math.abs(meterQ) : meterQ','meterQ'),
'still-outline':('const core = still ?','const core = false ?'),
}
def go(n):
    d=f'{H}/m/{n}'; shutil.rmtree(d,ignore_errors=True); subprocess.run(['cp','-al',f'{H}/mut',d],check=True); os.unlink(f'{d}/{C}')
    m=M[n]
    if m=='OLD': t=open(f'{H}/old/{C}').read()
    elif m:
        assert src.count(m[0])==1,(n,src.count(m[0])); t=src.replace(*m)
    else: t=src
    open(f'{d}/{C}','w').write(t)
    e=dict(os.environ,PYTHONPATH='tests/hastub:custom_components',HPO_PLANDATA=PD)
    r=subprocess.run(['node','tests/pv_only.mjs'],cwd=d,env=e,capture_output=True,text=True)
    o=r.stdout+r.stderr; f=[l.strip()[:230] for l in o.split('\n') if re.search(r'\bFAIL|Error:',l)]
    s=f'{n}: ok={o.count("  ok ")} red={len(f)} rc={r.returncode}\n'+''.join(f'    {x}\n' for x in f)
    print(s[:900],flush=True); shutil.rmtree(d)
PD=sys.argv[1]
with ThreadPoolExecutor(3) as p: list(p.map(go,M))
