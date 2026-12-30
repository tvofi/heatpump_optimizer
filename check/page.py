"""page.py -- the published plan page, with the note's words put in: what still says close beside a date? run: python3 page.py PLAN.html"""
import re, sys, html
t=open(sys.argv[1]).read()
tile=re.findall(r'<div class="stat (?:end|alt)">.*?</div>',t,re.S); print("tiles today:",tile)
sub=[("projected programme close","schedule ends"),("close without pauses","schedule ends without pauses"),("paused before close","paused before the schedule ends"),("before the close.","before the schedule ends."),("UTC with pauses","UTC with token pauses"),("Closure ","The schedule ends "),("planned closure","schedule end"),("preliminary closure","preliminary schedule ends"),("merge batches, closure ","merge batches, the schedule ends "),(">closure ",">schedule ends "),("Projected (UTC)","Scheduled (UTC)"),("closes the programme","is the schedule's last stamp")]
u=t
for a,b in sub: print(f"  {t.count(a):3d} x {a!r}"); u=u.replace(a,b)
u=re.sub(r'<(script|style)\b.*?</\1>',' ',u,flags=re.S)
D=re.compile(r"\d{4}-\d\d-\d\d|\b\d{1,2} (?:Jan|Dec|Nov|Feb|Mar)\b|\b(?:Jan|Dec|Nov|Feb) \d{1,2}\b"); C=re.compile(r"clos(?:e|es|ing|ure)\b",re.I)
for name,x in (("raw html",u),("text only",html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",u))))):
    d=[m.span() for m in D.finditer(x)]; hit=[]
    for m in C.finditer(x):
        if any(b>m.start()-80 and a<m.end()+80 for a,b in d): hit.append(x[max(0,m.start()-60):m.end()+50].replace("\n"," "))
    print(name,"close-words within 80 characters of a date:",len(hit)); [print("   ",h) for h in hit[:14]]
