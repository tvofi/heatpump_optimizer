import re,sys
def load(t):
    d={}
    for l in open(f'levels_{t}.txt'):
        m=re.match(r'RESULT (\S+) J=(\S+) bill=(\S+) room_min=(\S+) dhw_breach=(\S+)',l)
        if m: d[m[1]]=tuple(map(float,m.groups()[1:]))
    return d
b=load('base'); tags=['l40','l60','l75','l90','l100','r1','r2','r3']
D={t:load(t) for t in tags}
print('cell'.ljust(48),'base'.rjust(10),*[t.rjust(7) for t in tags])
for c in b:
    print(c.ljust(48),f'{b[c][0]:10.4f}',*[f'{100*(b[c][0]-D[t][c][0])/abs(b[c][0]):7.3f}' for t in tags])
for t in tags:
    nf=[100*(b[c][0]-D[t][c][0])/abs(b[c][0]) for c in b if '/flat/' not in c]
    fl=[100*(b[c][0]-D[t][c][0])/abs(b[c][0]) for c in b if '/flat/' in c]
    jb=[ (b[c][0]+b[c][3]) - (D[t][c][0]+D[t][c][3]) for c in b if '/flat/' not in c]
    print(t,'nonflat mean %.3f better %d worse %d | flat mean %.4f | J+breach worse %d'%(sum(nf)/len(nf),sum(x>1e-4 for x in nf),sum(x<-1e-4 for x in nf),sum(fl)/len(fl),sum(x<-1e-6 for x in jb)))
