import re,sys
p="custom_components/heatpump_optimizer/topology.py"
keys=["Valve on the upper floor, lower floor fed direct","Separate lower floor shunt",
"Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.",
"A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.",
"a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)"]
langs=sys.argv[1].split(",")
src=open(p).read()
for L in langs:
    m=re.search(r"^_%s: dict\[str, str\] = \{\n(.*?)^\}"%L,src,re.S|re.M)
    body=m.group(1); nb=body
    for k in keys:
        pat=r'    %s:\s*\n?\s*"(?:[^"\\]|\\.)*",\n'%re.escape('"'+k+'"')
        nb,n=re.subn(pat,"",nb); assert n==1,(L,k,n)
    src=src[:m.start(1)]+nb+src[m.end(1):]
open(p,"w").write(src); print("removed 5 entries from",langs)
