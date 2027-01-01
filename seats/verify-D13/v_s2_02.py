"""D13-s2-02: effect of judging `code-defect` real, on load() itself. RUN (audit-r13-D13-s2): python3 <this> <bus repo>"""
import sys,collections
sys.path[:0]=['tools/audit/seat']
import review_strength as r
from pathlib import Path
print(r.class_sets(r.verdict_classes(open(r.WAVE_SCRIPT).read()),r.REAL_CATCH|r.REAL_EXTRA))
out,_=r.load(Path(sys.argv[1]),'origin')
a=[v for v in out if v['kind']=='blocked']
b=[v for v in a if r.when('2026-12-21T15:14:23Z')<=v['t']<=r.when('2026-12-31T19:15:35Z')]
print('bus blocks',len(b),collections.Counter((v['raw_cls'],v['real']) for v in b))
print('all-time blocks',len(a),'code-defect',[(v['pr'],str(v['t'])[:16]) for v in a if v['cls']=='code-defect'])
last=[v for v in a if v['t']<=r.when('2026-12-31T19:15:35Z')]
ok=lambda v:v['real'] or v['cls'] in r.REAL_EXTRA
for n in (20,30): print('last',n,'real k',sum(map(ok,last[-n:])),'with code-defect',sum(ok(v) or v['cls']=='code-defect' for v in last[-n:]))
