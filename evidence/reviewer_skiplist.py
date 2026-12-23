"""entities.py:32184-32218's set rule (rebuilt by the reviewer) at the head and on the NOT_A_TEST mutant."""
import re,sys,importlib.util,os
H=os.environ['HOME']
for n,r in (('head',H+'/wt'),('NOT_A_TEST entry removed',H+'/mut/nat')):
    t=open(H+'/wt/tests/run.sh').read().split('# The grep above proves')[0]
    w={x for m in re.findall(r'^    ([\w.|]+\.(?:py|mjs))\) continue ;;',t,re.M) for x in m.split('|')}
    sys.path.insert(0,r+'/tests'); s=importlib.util.spec_from_file_location('c',r+'/tests/closure.py'); c=importlib.util.module_from_spec(s); sys.modules['c']=c; s.loader.exec_module(c); sys.path.pop(0)
    print(n,'skipped by run.sh but selectable:',sorted(w-(c.NOT_A_TEST|set(c.DRIVEN_BY_OTHERS))))
