# cut.py: module cuts (first top-level name of each module) -> cycles, surface
import json,collections,sys
g=json.load(open('g.json'));own={n:r['i'] for r in g for n in r['names']}
CUTS=[l.split() for l in open('cuts.txt') if l.strip() and l[0]!='#']
def mods():
    st=[(own[n] if n!='^' else 0,m) for m,n in CUTS]; assert st==sorted(st),[x for x,y in zip(st,sorted(st)) if x!=y]
    M={};k=0
    for r in g:
        while k+1<len(st) and st[k+1][0]<=r['i']:k+=1
        M[r['i']]=st[k][1]
    return M
if __name__=='__main__':
    M=mods();adj=collections.defaultdict(dict);sz=collections.Counter()
    for r in g:
        sz[M[r['i']]]+=r['to']-r['from']+1
        for n in r['uses']:
            if M[own[n]]!=M[r['i']]: adj[M[r['i']]].setdefault(M[own[n]],set()).add(n)
    from cyc import scc
    nodes=[m for m,_ in CUTS]
    a={m:set(adj[m]) for m in nodes}
    for c in scc(nodes,a):
        if len(c)>1:
            print('CYCLE',sorted(c,key=nodes.index))
            for x in c:
                for y in c:
                    if y in adj[x] and nodes.index(y)>nodes.index(x): print('   fwd',x,'->',y,sorted(adj[x][y]))
    pub={n for m in adj for y in adj[m] for n in adj[m][y]}
    print('public',len(pub),'of',len(own),round(len(pub)/len(own),3))
    for m in nodes: print(f"{m:16} {sz[m]:5} lines  own {sum(len(r['names']) for r in g if M[r['i']]==m):3} public {sum(1 for n in pub if M[own[n]]==m):3} imports {sum(len(v) for v in adj[m].values()):3} from {len(adj[m])}")
    if len(sys.argv)>1:
        for x in sys.argv[1:]:
            print(x,{y:sorted(v) for y,v in adj[x].items()})
