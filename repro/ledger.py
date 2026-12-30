"""Ledger entries whose recorded source line is no longer in the named function's file (per tree)."""
import json,glob,os,sys
for t in sys.argv[1:]:
    bad=set(); n=0; cache={}
    for f in glob.glob(t+'/tests/mutation_ledger/**/*.json',recursive=True):
        try: d=json.load(open(f))
        except Exception as e: bad.add(('UNREADABLE',f)); continue
        for e in (d if isinstance(d,list) else [d]):
            if not isinstance(e,dict) or 'old' not in e or 'anchor' not in e: continue
            n+=1; p=e['anchor'].split(':')[0]
            src=cache.setdefault(p,open(t+'/'+p).read() if os.path.exists(t+'/'+p) else '')
            if e['old'] not in src: bad.add((e['anchor'].split('/')[-1],e['old'].strip()[:150]))
    print(os.path.basename(t),n,'entries,',len(bad),'stale'); globals()['b_'+os.path.basename(t)]=bad
for x in sorted(b_join-b_prev-b_late): print('ONLY IN JOIN',x)
print('late-stale also in join', len(b_join&b_late), 'prev-stale also in join', len(b_join&b_prev))
