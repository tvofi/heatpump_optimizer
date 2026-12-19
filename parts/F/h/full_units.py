"""Rebuild full unit text from doc lines using unit-text prefixes. Writes units_full.tsv"""
import sys, collections
units=sys.argv[1]; outp=sys.argv[2]
byline=collections.defaultdict(list)
for l in open(units):
    p=l.rstrip('\n').split('\t')
    byline[(p[0].split('#')[0],int(p[1]))].append((p[0],p[2],'\t'.join(p[3:])))
cache={}
o=open(outp,'w'); bad=0
for (f,ln),us in byline.items():
    if f not in cache: cache[f]=open(f).read().split('\n')
    lines=cache[f]
    # paragraph may span lines; take from ln until blank line
    para=[]; i=ln-1
    while i<len(lines) and lines[i].strip()!='' :
        if i>ln-1 and (f,i+1) in byline: break
        para.append(lines[i]); i+=1
        if lines[ln-1].startswith('|') : break
        if lines[ln-1].startswith('```'): break
    text=' '.join(x.strip() for x in para) if not lines[ln-1].startswith('|') else lines[ln-1]
    pos=[]; cur=0
    for uid,k,t in us:
        key=t[:40].strip()
        j=text.find(key,cur)
        if j<0: j=text.find(key)
        if j<0: bad+=1; j=cur
        pos.append(j); cur=j+1
    for n,(uid,k,t) in enumerate(us):
        end=pos[n+1] if n+1<len(us) else len(text)
        full=text[pos[n]:end].strip() if len(t)>=195 else t
        o.write(f"{uid}\t{ln}\t{k}\t{full}\n")
print('unmatched',bad, file=sys.stderr)
