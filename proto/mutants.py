import tempfile,re,subprocess,sys,os,concurrent.futures as cf
s=open(sys.argv[1]).read()  # usage, in the checkout: mutants.py <output of fewer.py>;P='custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js'
M={'statesOf returns nothing':('(hass && hass.states) || {}','{}'),
'storedPositions ignores the store':('typeof topo.positions === "object" ? topo.positions : {};','typeof topo.positions === "object" ? {} : {};'),
'send swallows the refusal':('.catch((err) => this.slotResult(failedCall(this.host.hass, failKey, err), "dearer"))','.catch(() => {})'),
'laneHit gives a time off the lanes':('at: data.channel ? timeAtClientX(','at: true ? timeAtClientX('),
'pressedDraft does not read the fields':('    stop(ev);\n    this.onSlotEdit(ev);\n    return this.draft();','    stop(ev);\n    return this.draft();'),
'pressedDraft lets the press travel':('    stop(ev);\n    this.onSlotEdit(ev);\n    return this.draft();','    this.onSlotEdit(ev);\n    return this.draft();')}
def one(kv):
    i,(n,(a,b))=kv;d=os.path.join(tempfile.gettempdir(),f'card-mutant-{i}')
    assert s.count(a)==1,(n,s.count(a))
    subprocess.run(['git','worktree','add','-q','--detach',d,'HEAD'],check=False)
    open(f'{d}/{P}','w').write(s.replace(a,b))
    r=subprocess.run(['node','tests/card.mjs'],cwd=d,capture_output=True,text=True);f=[l.strip()[:110] for l in r.stdout.split('\n') if re.match(r'\s*FAIL',l)]
    return f"{'killed  ' if r.returncode else 'SURVIVED'} {n} | {len(f)} failed {f[:1]}"
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,enumerate(M.items())):print(r,flush=True)
