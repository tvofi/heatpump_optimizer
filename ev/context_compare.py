import subprocess,re,difflib
def g(*a): return subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout
def f(a,b):
    d={};c=None
    for l in g('diff','--no-renames','-U3',a,b).splitlines():
        if l.startswith('diff --git'): c=l.split(' b/')[-1]; d[c]=[]
        elif l.startswith('index '): pass
        elif l.startswith('@@'): d[c].append('@@'+re.sub(r'@@.*?@@','',l))
        else: d[c].append(l)
    return d
for pr,ob,o,nb,n in [('4808','a1e6856484','9e37c828db','1cae42546b','cfd6c77fc5'),('4852','d61fb33c08','dd42e81cca','cfd6c77fc5','fa69ae2fb1'),('4851','c2f41ca8ac','c541b389b3','fa69ae2fb1','d1924d8eb4')]:
    A,B=f(ob,o),f(nb,n); print('=====',pr,'files',len(A),'identical with 3 lines of context',sum(A[k]==B.get(k) for k in A))
    for k in sorted(A):
        if A[k]!=B.get(k) and not k.endswith(('budgets.json','claimed_drift.txt')):
            print('---',k)
            for l in difflib.unified_diff(A[k],B.get(k,[]),lineterm='',n=0):
                if not l.startswith(('---','+++','@@ ')): print('   ',l[:190])
