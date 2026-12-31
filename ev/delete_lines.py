"""Contract step 1: delete each production statement of the delta in roster_lib._unsettled; --self-test must go red. Run in a throwaway tree."""
import subprocess,sys
L='tools/audit/seat/roster_lib.py'; s=open(L).read()
D={'return next(...)':'    return next((w for w in whys if w), None)\n','implemented answers':'        if kind == "implemented":\n            return None\n        if kind == "moved":\n            whys@@        if kind == "moved":\n            whys',
'no copy':'    if not whys:\n        return f"{gid} holds no carry with its text"\n','not a copy':'        if held != text and not held.endswith(": " + text):\n            continue\n',
'pending reason':'            whys.append(f"it is pending at {gid}, which cannot receive a carry")\n@@            pass\n','moved on':'            whys.append(_unsettled(text, arg, groups, seen | {gid}))\n@@            pass\n','settled copy':'            whys.append(None)\n@@            pass\n'}
for n,a in D.items():
    a,_,b=a.partition('@@'); assert s.count(a)==1,n; open(L,'w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,L,'--self-test'],capture_output=True,text=True); red=[x for x in (r.stdout+r.stderr).splitlines() if x.lstrip().startswith('FAIL')]
    print('killed  ' if r.returncode else 'SURVIVED','delete:',n,'red',len(red),flush=True)
open(L,'w').write(s)
