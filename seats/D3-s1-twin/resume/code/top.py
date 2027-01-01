import ast,json
src=open("tests/features.py").read(); L=src.splitlines()
t=ast.parse(src).body; tm=json.load(open("@ROOT@/work/trace/features.json"))["times"]
for x,i in sorted(((x,i) for i,x in enumerate(tm)),reverse=True)[:30]:
    print(round(x),i,t[i].lineno,t[i].end_lineno,L[t[i].lineno-1][:130])
