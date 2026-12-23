"""Execute only the digest block of review_packet's self-test, against the module and against mutants of open_class_digest."""
import sys, re, textwrap, types
root=sys.argv[1]; sys.argv=['x']; sys.path[:0]=[root+'/tools/audit/seat',root+'/tests',root+'/tools/pr',root+'/tests/hastub']
p=root+'/tools/audit/seat/review_packet.py'; src=open(p).read()
a=src.index('    # A FIXED class list'); b=src.index('    huge_bc = {',a); block=textwrap.dedent(src[a:b])
def run(s):
    m=types.ModuleType('rp'); m.__file__=p; sys.modules['rp']=m; exec(compile(s,p,'exec'),m.__dict__)
    res=[]; m.__dict__['check']=lambda n,ok,*a:res.append((n,bool(ok)))
    exec(compile(block,'block','exec'),m.__dict__); return [n[:75] for n,ok in res if not ok],len(res)
print('unmutated: failed',run(src))
def r(o,n):
    assert src.count(o)==1,(src.count(o),o); return src.replace(o,n)
row='rows.append((not hit, -total, -mx, cid, mech))'
M={'seam hit ignored':r(row,'rows.append((True, -total, -mx, cid, mech))'),'total ignored':r(row,'rows.append((not hit, 0, -mx, cid, mech))'),
'total ascending':r(row,'rows.append((not hit, total, -mx, cid, mech))'),'max ignored':r(row,'rows.append((not hit, -total, 0, cid, mech))'),
'no sort':r('    rows.sort()\n    top = rows[:8]','    top = rows[:8]'),'nine rows':r('top = rows[:8]','top = rows[:9]'),'seven rows':r('top = rows[:8]','top = rows[:7]'),
'status not read':r('if entry.get("kind") != "production" or entry.get("status") != "open":','if entry.get("kind") != "production":'),
'kind not read':r('if entry.get("kind") != "production" or entry.get("status") != "open":','if entry.get("status") != "open":'),
'tie by reverse id':r('    rows.sort()\n    top','    rows.sort(key=lambda x:(x[0],x[1],x[2],[-ord(c) for c in x[3]]))\n    top')}
for k,s in M.items():
    f,n=run(s); print('killed  ' if f else 'SURVIVED',k,len(f),'of',n)
