import sys,json,os
root,out,names=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
sys.path[:0]=[os.path.join(root,'tests'),os.path.join(root,'custom_components')]
os.chdir(root); import golden
print(golden.__file__,flush=True)
sc=golden.coordinator_scenarios(); res={}
for n in names:
    if n in sc: res[n]=golden.capture_coordinator(sc[n])
    else:
        spec=next(v for k,v in golden.SCENARIOS.items() if k==n); res[n]=golden.capture(n,spec)
    print(n,flush=True)
json.dump(res,open(out,'w'),default=str)
