import sys,re
sys.path.insert(0,'tools/audit');import text_ledger as t
f,out=sys.argv[1],sys.argv[2];src=open(f).read();lines=src.splitlines(True)
for uid,line,kind,txt in t.units_of(f,src,'D5'):
    n=txt.count("\n")+3
    for p in re.split(r'\n\s*\n|\n\s*(?:[*-]|\d+\.) ',re.sub(r'(?m)^\s*#+:? ?','',txt)):
        for s in re.split(r'(?<=[.!?;])\s+(?=[A-Z(#*0-9:\x60]|v\d)',' '.join(p.split())):
            ws=s.split()
            if len(ws)>40:
                mid=len(ws)//2
                for k in sorted(range(1,len(ws)-1),key=lambda k:abs(k-mid)):
                    w=ws[k]
                    if not re.fullmatch(r'[a-z]+',w) or s.count(f' {w} ')!=1: continue
                    for i in range(line-1,min(len(lines),line-1+n)):
                        if f' {w} ' in lines[i] and lines[i].count(f' {w} ')==1:
                            lines[i]=lines[i].replace(f' {w} ',f'. {w.capitalize()} ',1)
                            open(out,'w').write(''.join(lines));print(f"split at line {i+1} word {w}",file=sys.stderr);sys.exit(0)
