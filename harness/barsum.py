"""bar.py outputs of two trees: cases over 1.1 x the base's energy. usage: barsum.py <base.txt> <head.txt>"""
import re,sys
P=lambda p:{m[1]:(float(m[2]),int(m[3]),float(m[4])) for l in open(p) if "NOBAR" not in l and (m:=re.match(r"(.*?) \| \S+ kWh/3h ([\d.]+) starts (\d+) setmax ([\d.]+)",l))}
a,b=P(sys.argv[1]),P(sys.argv[2]); w=[k for k in a if b[k][0]>1.1*a[k][0]]
print(len(a),"cases, over 1.1 x base:",len(w),"| more starts:",sum(b[k][1]>a[k][1] for k in a),"| kWh in all",round(sum(v[0] for v in a.values()),1),round(sum(v[0] for v in b.values()),1)); [print("  ",k,"(kWh, starts, highest) base",a[k],"head",b[k]) for k in w]
