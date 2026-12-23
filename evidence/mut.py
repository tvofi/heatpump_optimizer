import subprocess,sys,pathlib,re
m=pathlib.Path(sys.argv[1]); f=m/'text_ledger.py'; src=f.read_text()
muts={'null control (unmutated)':None,
'unrowed not counted':('unrowed = sorted(ids - set(by_id))','unrowed = []'),
'unrowed ignored in rc':('if (unrowed or orphan or malformed)','if (orphan or malformed)'),
'plant always refused':('refused = bool(planted) and not set(u[0] for u in planted) & {r[0] for r in rows}','refused = True'),
'plant rc dropped':('rc |= 0 if refused else 1','rc |= 0'),
'unverifiable needs no truth':('verdict != "true" and not truth.strip()','verdict == "false" and not truth.strip()')}
for n,x in muts.items():
    if x: assert src.count(x[0])==1,n
    f.write_text(src.replace(*x) if x else src)
    p=subprocess.run([sys.executable,str(f),'--self-test'],capture_output=True,text=True)
    print(n,'rc=%d'%p.returncode,[l.strip() for l in p.stdout.splitlines() if 'FAIL ' in l])
f.write_text(src)
sys.path.insert(0,str(m)); import text_ledger as t
doc=m/'a.md'; doc.write_text('One claim here. Another claim there.\n')
us=t.enumerate_units(m,['a.md'],'D6'); H='\t'.join(t.HEADER)
def run(name,rows):
    out=[]; rc=t.run_check(m,['a.md'],'D6','\n'.join([H]+rows),True,out.append); print(name,'rc=%d'%rc,[o.strip() for o in out if 'malformed ' in o or 'unrowed' in o])
row=lambda u,c,r,tr:'\t'.join([u[0],'1','claim',c,r,'unverifiable',tr])
run('both unverifiable, truth only, no command/result',[row(u,'','','not checked') for u in us])
run('both unverifiable, command - and result NOT-REACHED',[row(u,'-','NOT-REACHED','not checked') for u in us])
run('one unit left unrowed',[row(us[0],'-','NOT-REACHED','not checked')])
