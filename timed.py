import json,os
H=os.path.expanduser("~/")
# update 4 is the in-process reload's light refresh (no solve), so the seven timed cycles are updates 3,6,8,10,12,14,16
T=(3,6,8,10,12,14,16)
for n in ("tag-base","tag-head","cnt-cure"):
    s=json.load(open(H+n+".json"))["solves"]
    print(n,"timed",sum(x["counts"]["nfev"] for x in s if x["cycle"] in T),"all",sum(x["counts"]["nfev"] for x in s),"live plans",sum(x["counts"]["nfev"] for x in s if not x["asks"]))
