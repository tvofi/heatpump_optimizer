import sys,collections,re
c=collections.Counter(); n=0; inc=collections.Counter()
for l in open(sys.argv[1]):
    st,k=l.rsplit(" ",1); k=int(k); n+=k
    fr=st.split(";")
    c[re.sub(r":\d+\)",")",fr[-1])]+=k
    for f in {re.sub(r":\d+\)",")",x) for x in fr}: inc[f]+=k
print(n)
for f,k in inc.most_common(70): print(round(100*k/n,1),f)
print("-- leaf")
for f,k in c.most_common(25): print(round(100*k/n,1),f)
