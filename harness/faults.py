import shutil,subprocess as sp,json,os
o='BOX/eq/7c9b851d86/'; w='BOX/eq/wt-7c9b851d86'; tree=sp.run(['git','rev-parse','HEAD^{tree}'],cwd=w,capture_output=True,text=True).stdout.strip()
def go(n,f):
    d='BOX/eq/f'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(o+'in',d+'/in'); f(d+'/in/closures-shard-2')
    p=sp.run(['python3','tests/closure.py','shard-join','--scripts-from',o+'roster','--tree',tree,'--of','2','--in-dir',d+'/in','--out-dir',d+'/out'],cwd=w,capture_output=True,text=True)
    print(f'{n:44} rc={p.returncode} table written={os.path.isdir(d+"/out")} | {(p.stdout+p.stderr).strip().splitlines()[0][:110]}')
def dies(s): os.remove(s+'/shard-receipt.json'); [os.remove(f'{s}/{x}') for x in [y for y in sorted(os.listdir(s)) if y.endswith('.json')][3:]]
def empty(s): shutil.rmtree(s); os.mkdir(s)
def stale(s):
    r=json.load(open(s+'/shard-receipt.json')); r['tree']='0'*40; json.dump(r,open(s+'/shard-receipt.json','w'))
def one(s): os.remove(s+'/'+sorted(x for x in os.listdir(s) if x.endswith('.json') and 'receipt' not in x)[0])
go('null control',lambda s:None); go('shard dies midway (no receipt)',dies); go('shard cancelled (no artifact)',shutil.rmtree); go('shard returns nothing (empty artifact)',empty); go('receipt of another tree',stale); go('one recording lost after the receipt',one)
