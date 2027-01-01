"""V2 (verify-D5-1) for findings 52-54: own comment reader and own sentence splitter, nothing shared with mech.py or concise.py but the file list.
Metric C5: comment blocks / docstrings with a sentence over 40 words. A sentence ends at . ! ? followed by space or end; blank lines, list items and indented table rows (two or more spaces inside the line) start a new one; a word holds a letter or digit.
strict = also ending at ':' and ';' (the finder's rule). code = units in which over half the long sentence's lines are embedded code (heredoc programs in hooks).
Run (root of a copy of the baseline tree): python3 <this>"""
import ast,io,re,tokenize,csv,collections,sys
files=sorted({r.split('\t')[0].split('#')[0] for r in open('dev/audit/rounds/round13/D5/s1/LEDGER_M4.tsv').read().split('\n')[1:] if r})
def units(f):
    s=open(f).read(); ls=s.split('\n'); out=[]
    if f.endswith('.py'):
        for n in ast.walk(ast.parse(s)):
            if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and ast.get_docstring(n): out.append((n.body[0].lineno,ast.get_docstring(n)))
        com={t.start[0]:t.string.lstrip('#: ') for t in tokenize.generate_tokens(io.StringIO(s).readline) if t.type==tokenize.COMMENT and not ls[t.start[0]-1][:t.start[1]].strip()}
    else:
        com={}; on=False
        for i,l in enumerate(ls,1):
            t=l.strip()
            if f.endswith('.sh'):
                if t.startswith('#') and not t.startswith('#!'): com[i]=t[1:]
            elif on or t.startswith(('//','/*')):
                com[i]=re.sub(r'^(/\*+|//+|\*+/?)|\*/$','',t); on=(on or t.startswith('/*')) and '*/' not in t
    prev=None
    for i in sorted(com):
        if prev!=i-1: out.append((i,'')); 
        out[-1]=(out[-1][0],out[-1][1]+'\n'+com[i]); prev=i
    return out
def longest(t,strict):
    best=0
    for para in re.split(r'\n\s*\n|\n\s*(?:[-*]|\d+[.)])\s|\n(?=\s*\S+(?: \S+)* {2,}\S)',t):
        for s in re.split(r'(?<=[.!?:;])\s+' if strict else r'(?<=[.!?])["\')*`]*\s+',' '.join(para.split())): best=max(best,sum(bool(re.search(r'\w',w)) for w in s.split()))
    return best
for strict in(False,True):
    per=collections.Counter(f for f in files for _,t in units(f) if longest(t,strict)>40); k='strict' if strict else 'plain'
    print(f"RESULT c5_long_units_{k}={sum(per.values())} units in {len(per)} files"); print('  ',dict(per.most_common(8)))
if '--null' not in sys.argv: print("RESULT null_short_text=",longest('word '*40+'.',True)>40,"RESULT planted=",longest('word '*41+'.',True)>40)
