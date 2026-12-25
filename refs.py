"""refs.py <head tree> <census.tsv>: per added or changed def/class/const of part A1: code lines, branches, and how often its name is read in the package (outside its own body) and in tests."""
import ast,sys,pathlib,collections,re
root=pathlib.Path(sys.argv[1]); P=root/"custom_components/heatpump_optimizer"
uses=collections.defaultdict(list)
for p in P.glob("*.py"):
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load): uses[n.id].append((p.name,n.lineno))
        elif isinstance(n,ast.Attribute): uses[n.attr].append((p.name,n.lineno))
tests="\n".join(p.read_text() for p in (root/"tests").glob("*.py"))
for l in open(sys.argv[2]):
    f,ln,k,o,st,x=l.rstrip("\n").split("\t"); ln=int(ln)
    if k not in("def","class","const") or st=="moved": continue
    src=(P/f).read_text(); name=(o if k!="const" else re.split(r"[ :=]",x)[0]).split(".")[-1]
    nd=next((n for n in ast.walk(ast.parse(src)) if getattr(n,"lineno",0)==ln and isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign))),None)
    end=nd.end_lineno; br=sum(isinstance(n,(ast.If,ast.IfExp,ast.For,ast.While,ast.BoolOp,ast.ExceptHandler,ast.comprehension)) for n in ast.walk(nd))
    r=[u for u in uses[name] if not(u[0]==f and ln<=u[1]<=end)]
    print(f,ln,k,name,st,end-ln+1,br,len(r),len(re.findall(r"\b%s\b"%re.escape(name),tests)),sep="\t")
