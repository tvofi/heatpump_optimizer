"""Rows of the plan per list at two past commits: how many numbered above the upper list's highest sit in the governance queue.

Command: REPO=<git repository> python3 past_rows.py   Expected: the `out` pattern of its row in checks.jsonl, exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os,subprocess,re
def g(*a): return subprocess.run(['git','-C',os.environ['REPO'],*a],capture_output=True,text=True).stdout
for s in ['b8731c3','30b8a88']:
    L=g('show',f'{s}:docs/plan-2026-09-open-issues.md').split('\n')
    sec='';rows=[]
    for i,l in enumerate(L):
        if l.startswith('##'): sec=l
        m=re.match(r'- \[#(\d+)\]',l)
        if m: rows.append((sec,int(m[1]),i))
    q=[r for r in rows if r[0].startswith('### Governance queue')]
    u=[r for r in rows if not r[0].startswith('### Governance queue')]
    hi=max(n for _,n,_ in u); above=[r for r in rows if r[1]>hi]
    print(s,'upperhi',hi,'above',len(above),'inq',len([r for r in above if r in q]),'gap',q[-1][2]-u[-1][2],set(r[0][:20] for r in rows))
