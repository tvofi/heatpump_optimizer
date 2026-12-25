"""The issues' own mutants that refusal_sites.py does not draw: each applied alone, the tool's self-test run in the box. survived = rc 0."""
import os,sys,re,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,os.environ['S']); import refusal_live as R
C=os.environ['CLONE']; T='tools/audit/seat/'
M=[
 ('4624 comments unread',T+'ci_pause.py','self._verdicted(p["n"]) is not False','self._verdicted(p["n"]) is True'),
 ('4624 fork',T+'ci_pause.py','if p["n"] in held or p["fork"]:','if p["n"] in held:'),
 ('4627 plant','tools/audit/text_ledger.py','rc |= 0 if refused else 1','rc |= 0'),
 ('4627 verdict','tools/audit/text_ledger.py','if verdict != "-":','if False:'),
 ('4627 unknown kind','tools/audit/text_ledger.py','malformed.append((unit, f"kind {kind!r} not claim or no-claim"))','pass'),
 ('4627 short row','tools/audit/text_ledger.py','if len(r) != len(HEADER):','if False:'),
 ('4628 instrument',T+'plan_audit.py','if fork["instrument"] != stamp["instrument"]:','if False:'),
 ('4629 orphan unpushed','tools/audit/worktree_gc.sh','if [ "$(unpushed_of "$seat_real/wt")" != 0 ]; then','if false; then'),
 ('4631 window',T+'scorecard.py','WINDOW_CANCEL = 50','WINDOW_CANCEL = 49'),
 ('4616 head moved',T+'merge_pr.sh','[ "$live" = "$S" ] || { echo "HEAD MOVED: $live"; exit 1; }',':'),
 ('4380 grace row',T+'orchestrator_tick.py','elif hours <= self.grace_hours:','elif False:'),
 ('4638 reproduced','dev/audit/rca/inherited_red.py',' or not reproduced(first_parent, red_sha, fam, read_runs, at)',''),
]
src=Path(C,T+'agy_compact_done.sh').read_text().splitlines(keepends=True)
jobs=[]
for n,f,o,w in M:
    s=Path(C,f).read_text(); c=s.count(o)
    if c!=1: print('ANCHOR',n,c); continue
    jobs.append((n,f,s.replace(o,w)))
for i,l in enumerate(src):
    if i>60 and re.search(r'\bfail=1\b',l): jobs.append((f'4623 compact:{i+1}',T+'agy_compact_done.sh',"".join(src[:i])+l.replace('fail=1',':')+"".join(src[i+1:])))
with cf.ThreadPoolExecutor(3) as ex:
    for (n,f,_),(rc,s,t) in zip(jobs,ex.map(lambda j:R.run(C,j[1],j[2],200),jobs)): print('SURVIVED' if rc==0 else f'killed rc={rc}',n,f"{s}s",t.split('|ERR|')[0].strip().splitlines()[-1][-90:] if t.strip() else '',flush=True)
