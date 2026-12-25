import re
def load(p):
    d={}
    for l in open(p):
        assert l.startswith("RESULT "), l
        a=l.split(); k=(a[1],a[2],a[3] if p.split('/')[-1].startswith('drop') and len(a)>3 and a[3] in('today','blind','served','served+off') else '')
        d[k]=l.strip()
    return d
def g(l,key):
    m=re.search(key+r"=([\d.]+)",l); return float(m.group(1)) if m else 0
base={t:load(f"<box>/wf/logs/{t}-base.txt") for t in ("charge","drop")}
for v in "base base2 fall latch gap kept planted".split():
    out=[v]; wr=fy=n=wr_nl=0; kwh=0; ch={}
    for t in ("charge","drop"):
        d=load(f"<box>/wf/logs/{t}-{v}.txt"); assert d.keys()==base[t].keys()
        ch[t]=[k for k in d if d[k]!=base[t][k]]
        out.append(f"{t} changed {len(ch[t])}/{len(d)}")
        out.append(f"energy_changed {sum(any(g(d[k],x)!=g(base[t][k],x) for x in ('dhw_kwh','space_kwh','tank_end')) for k in d)}")
        out.append(f"dhw_kwh_total {sum(g(l,'dhw_kwh') for l in d.values()):.2f}")
        if t=="charge":
            for k,l in d.items():
                a,b=map(int,re.search(r"flag_wrong=(\d+)/(\d+)",l).groups()); wr+=a;n+=b; fy+=int(g(l,'false_yes'))
                if not k[0].startswith("later_both"): wr_nl+=a
            out.append(f"flag_wrong {wr}/{n} false_yes {fy} wrong_excl_later_both {wr_nl}")
    print(" | ".join(out))
    for t in ch:
        for k in ch[t]:
            if v in("latch","gap","fall","planted") or k[0].startswith("underway"):
                print("    ",t,"base:",base[t][k][7:150]); print("    ",t,v,":",load(f"<box>/wf/logs/{t}-{v}.txt")[k][7:150])
