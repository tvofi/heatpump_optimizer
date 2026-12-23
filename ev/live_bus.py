"""Reviewer's read-only probe: would appending to a live bus ref be refused for what the ref already holds? argv: seat dir, repo."""
import sys, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, sys.argv[1]); import content_guard as cg, ref_privacy as rp
repo=sys.argv[2]; ident=rp.Identity.of_host()
refs=subprocess.run(["git","-C",repo,"for-each-ref","--format=%(refname)","refs/busx"],capture_output=True,text=True).stdout.split()
def one(r):
    whole=cg.refusal(repo,r,strict=True,ident=ident)          # what append_commit asks: every commit over origin/main
    return r,whole
n=0; c=collections.Counter()
with ThreadPoolExecutor(3) as ex:
    for r,w in ex.map(one,refs):
        if w:
            n+=1; c.update(x.split()[1] for x in w); print(r.removeprefix("refs/busx/"),len(w),sorted({x.split()[1] for x in w}))
print(f"refs read {len(refs)}, refused for what they already hold {n}; by class {dict(c)}")
