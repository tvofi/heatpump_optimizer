"""show_sample.py: the sampled ledger rows in doubt, with the code around them. Run from the baseline root."""
import re,os
V=os.path.dirname(os.path.abspath(__file__))+"/../work/scratch/packets/"
want={"m3":{5:(8,6),6:(6,10),8:(2,3),16:(22,3),21:(14,3),23:(26,4),24:(3,3),26:(10,3),30:(2,3)},"m4":{3:(2,10),7:(2,12),9:(3,14),11:(2,6),21:(3,10),28:(3,24)}}
for m,w in want.items():
    for b in open(V+f"sample_{m}.md").read().split("\n## ")[0:]:
        h=re.match(r"(?:## )?m\d-(\d+) (\S+)\nline (\d+)",b)
        if h and int(h[1]) in w:
            up,dn=w[int(h[1])]; f=h[2].removeprefix("S:").split("#")[0]; l=int(h[3]); L=open(f).read().splitlines(); txt=b.split("TEXT:\n")[1].strip()
            print(f"### {m}-{h[1]} {h[2]} L{l}\nTEXT {txt[:900]}"); print("\n".join(f"{i+1}: {L[i][:330]}" for i in range(max(0,l-1-up),min(len(L),l+txt.count(chr(10))+dn))))
