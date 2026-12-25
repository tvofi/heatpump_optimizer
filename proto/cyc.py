import json,sys
sys.setrecursionlimit(9999)
g=json.load(open('g.json'));own={n:r['i'] for r in g for n in r['names']}
def scc(nodes,adj):
    idx={};low={};st=[];on=set();out=[]
    def go(v):
        idx[v]=low[v]=len(idx);st.append(v);on.add(v)
        for w in adj[v]:
            if w not in idx: go(w);low[v]=min(low[v],low[w])
            elif w in on: low[v]=min(low[v],idx[w])
        if low[v]==idx[v]:
            c=[]
            while 1:
                w=st.pop();on.discard(w);c.append(w)
                if w==v:break
            out.append(c)
    for v in nodes:
        if v not in idx: go(v)
    return out
adj={r['i']:{own[n] for n in r['uses']} for r in g}
if __name__=="__main__": pass
