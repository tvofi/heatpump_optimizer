import sys,importlib.util,pathlib
def load(p):
    s=importlib.util.spec_from_file_location('m'+str(abs(hash(p))),p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pkg=pathlib.Path('/root/wt/custom_components/heatpump_optimizer')
b=load('/root/wb/tools/audit/classes/p11_write_record.py');h=load('/root/wt/tools/audit/classes/p11_write_record.py')
B={(s[0],s[1]):s for s in b.scan(pkg)};H={(s[0],s[1]):s for s in h.scan(pkg)}
print('base seams',len(B),'flagged',sum(s[4] for s in B.values()),'head seams',len(H),'flagged',sum(s[4] for s in H.values()))
for k in sorted(set(B)|set(H)):
    f=lambda s:'-' if s is None else ('FLAG' if s[4] else 'guarded')+f'@{s[2]}'
    x,y=f(B.get(k)),f(H.get(k))
    if x.split('@')[0]!=y.split('@')[0]: print(k,x,'->',y)
    elif y.startswith('FLAG'): print('KEEP',k,y)
