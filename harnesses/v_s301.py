#!/usr/bin/env python3
"""Verifier harness, D13-s3-01. merged_prs() lists the newest-created 1200 merged PRs. From git alone: PR numbers (creation
order) in merge subjects; how many of the default window's PRs are among the newest 1200? Usage: v_s301.py <repo> <ref>..."""
import subprocess,re,sys
g=lambda *a:subprocess.run(["git","-C",sys.argv[1],*a],capture_output=True,text=True,check=True).stdout.splitlines()
prs=lambda r:{int(m[1]) for l in g("log","--first-parent","--format=%s",r) if (m:=re.match(r"Merge pull request #(\d+)",l) or re.search(r"\(#(\d+)\)$",l))}
W="v6.6.0..e336cc2c53"; win=prs(W)
print("window commits",len(g("rev-list","--first-parent",W)),"window PRs",len(win))
for ref in sys.argv[2:]:
    al=sorted(prs(ref),reverse=True); print(ref,"PRs merged after the window",len(prs("e336cc2c53.."+ref)),"window PRs in the newest 1200",len(win&set(al[:1200])))
