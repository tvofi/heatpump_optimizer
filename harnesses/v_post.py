#!/usr/bin/env python3
"""After the baseline: every `Fix review:` first line posted in the repository since the baseline commit, repo-wide
comment listing (a few calls). Does the red-block class persist? Usage: v_post.py"""
import json,subprocess,re,collections
from datetime import datetime
rows=[];n=1
while n<20:
    r=subprocess.run(["gh","api",f"repos/tvofi/heatpump_optimizer/issues/comments?since=2026-12-22T07:34:22Z&sort=created&direction=asc&per_page=100&page={n}"],capture_output=True,text=True)
    if r.returncode: print("ERR",r.stderr[:200]); break
    g=json.loads(r.stdout); rows+=g
    if len(g)<100: break
    n+=1
V=re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:)?(.*)")
c=collections.Counter(); print("calls",n,"comments",len(rows),"last",rows[-1]["created_at"] if rows else None)
for x in rows:
    if x["created_at"]<"2026-12-22T07:34:22Z": continue
    b=x["body"].strip(); m=V.match(b.split("\n")[0])
    if not m:
        if re.search(r"Fix review:\s*(merge|blocked)",b): c["verdict below first line"]+=1; print("  below",x["issue_url"].split("/")[-1],b[:90].replace("\n"," | "))
        continue
    c[(m[1],m[3])]+=1
    if m[1]=="blocked": print(" ",x["issue_url"].split("/")[-1],x["created_at"],m[3],m[4][:170], "| INHERIT-word" if re.search("inherited|main('s| carries| is red)|also red on main",b) else "")
    elif re.search(r"inherited",b): c["merge verdict naming an inherited red"]+=1
print(c)
