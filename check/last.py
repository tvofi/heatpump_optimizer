"""last.py -- done batches over 72 h by the own reader, and the stamp-table row against the note's 80-character rule. run: python3 last.py PLAN.html (own.py beside it)"""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import own
A=own.load("b6b4b63c0a68","12"); B=own.load("073e388475fb","12"); d=lambda G:{k for k in G if own.stage(G[k])=="done"}
print("done then",len(d(A)),"now",len(d(B)),"newly done",len(d(B)-d(A)),"no longer done",sorted(d(A)-d(B)))
t=open(sys.argv[1]).read()
for m in re.finditer(r'<td class="mono">round-close</td>',t):
    r=t[t.rfind("<tr>",0,m.start()):m.end()]; x=re.search(r"\d{4}-\d\d-\d\d[^<]*|\d\d (?:Jan|Dec)[^<]*",r); print("stamp row: characters from the date to 'close':", r.find("close",x.end())-x.end() if x else None, "|", re.sub(r"<[^>]+>"," ",r)[:160])
