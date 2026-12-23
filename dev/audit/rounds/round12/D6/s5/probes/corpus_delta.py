"""usage: corpus_delta.py sha:key... -> per-seed change of a corpus vector at a commit"""
import json,subprocess,sys,collections
def v(r): return json.loads(subprocess.run(['git','-C',__import__('os').environ['REPO'],'show',r+':tools/audit/archscore/calibration/corpus_vectors.json'],capture_output=True,text=True,check=True).stdout)
def d(c,k):
    a,b=v(c+'^'),v(c); x=[b[s].get(k,0)-a[s].get(k,0) for s in a if s in b and k in b[s] and k in a[s]]
    print(c,k,len(a),len(b),dict(collections.Counter(x)))
for c,k in [(x.split(':')) for x in sys.argv[1:]]: d(c,k)
