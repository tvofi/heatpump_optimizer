import re,sys
def sub(path, f):
    t=open(path,encoding='utf-8').read(); n=[0]
    def g(m): n[0]+=1; return f(m.group(1),m.group(2))
    t=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',g,t,flags=re.S); open(path,'w',encoding='utf-8').write(t); print(path,n)
P='custom_components/heatpump_optimizer/'
sub(P+'accuracy.py',lambda a,b:b.replace('import is_sunlit_interval','import InstallCapability, is_sunlit_interval'))
def co(a,b):
    r=b[:b.index('        # The replay')]
    return r+a[a.index('        # The replay'):]
sub(P+'coordinator.py',co)
sub(P+'thermal_learning.py',lambda a,b:a.replace('MeasuredCop, utc_elapsed_seconds','MeasuredCop'))
sub('tests/features_model.py',lambda a,b:a+'\n'+b)
