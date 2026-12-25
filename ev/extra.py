import sys,os,re,subprocess
H=os.environ['HOME']; sys.path[:0]=[os.environ['WT']+'/tools/audit/seat',os.environ['WT']+'/tests',H+'/h']
import batch_build as bb
R=os.environ['REPO']; part=sys.argv[1]
if part=='super':
    L=open(H+'/listing.txt').read(); vs,_=bb.read_verdicts(R,L)
    live=set(re.findall(r'^MEMBER \S+ (\w{40})',open(H+'/o/live3.txt').read(),re.M))
    for v in vs:
        if v.word=='merge' and v.sha in live:
            later=[w for w in vs if w.sha!=v.sha and w.when>v.when and not bb.missing(R,[w.sha]) and bb.contains(R,w.sha,v.sha)]
            print('live member',v.item,v.sha[:8],'later heads on top:',sorted({(w.item,w.sha[:8],w.word) for w in later})[:5])
if part=='jobs':
    r,p=bb.jobs(os.environ['WT']+'','638ef80fdb1f990188cb8d0341f410251e81b5bf'); print('\n'.join(x[:200] for x in r)); print('\n'.join(p)); print('REQUIRED missing:',bb.required_missing(open(H+'/whole.py').read(),p))
if part=='cover':
    # a, b, c inside host h; x and y each collide with h, not with each other; a, b, c collide pairwise
    f={frozenset('xh'),frozenset('yh'),frozenset('ab'),frozenset('bc'),frozenset('ac')}
    ins={k:frozenset() for k in 'abcxy'}|{'h':frozenset('abc')}
    c=bb.largest(list('abcxyh'),f,{k:set() for k in 'abcxyh'},ins); print('chosen',c,'covers',len(set(c)|set().union(*(ins[k] for k in c))),'| h alone covers 4')
