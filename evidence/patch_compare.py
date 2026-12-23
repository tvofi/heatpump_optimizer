import subprocess,sys,re,difflib
def g(*a): return subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout
def files(a,b):
    d={};cur=None
    for l in g('diff','--no-renames','-U0','--no-ext-diff',a,b).splitlines():
        if l.startswith('diff --git'): cur=l.split(' b/')[-1]; d[cur]=[]
        elif l.startswith(('index ','--- ','+++ ','new file','deleted')): continue
        elif l.startswith('@@'): continue
        else: d[cur].append(l)
    return d
for pr,o,nb,n in [('4808','9e37c828db','1cae42546b','cfd6c77fc5'),('4852','dd42e81cca','cfd6c77fc5','fa69ae2fb1'),('4851','c541b389b3','fa69ae2fb1','d1924d8eb4')]:
    ob=g('merge-base','origin/main',o).strip()
    A=files(ob,o);B=files(nb,n)
    print('=====',pr,'base',ob[:10],'files',len(A),len(B),'only-old',sorted(set(A)-set(B)),'only-new',sorted(set(B)-set(A)))
    for f in sorted(set(A)&set(B)):
        if A[f]!=B[f]:
            print('---',f)
            for l in difflib.unified_diff(A[f],B[f],lineterm='',n=0):
                if not l.startswith(('---','+++','@@')): print('   ',l[:220])
