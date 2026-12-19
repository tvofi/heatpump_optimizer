import json,re,sys
units=json.load(open(sys.argv[1]))
def sents(t):
    t=re.sub(r"^\s*(#:?|//|/\*+|\*/?)\s?","",t,flags=re.M)
    # split paragraphs and bullet lines as sentence boundaries
    paras=re.split(r"\n\s*\n|\n\s*(?=[-*•]\s|\d+[.)]\s)",t)
    out=[]
    for p in paras:
        p=" ".join(p.split())
        out+= [s for s in re.split(r"(?<=[.!?;:])\s+(?=[A-Z`(\"'*])",p) if s]
    return out
for u in units:
    for s in sents(u["text"]):
        n=len(s.split())
        if n>40: print(u["id"],u["line"],n,s[:160].replace("\t"," "),sep="\t")
