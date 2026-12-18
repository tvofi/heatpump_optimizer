import sys,re,importlib.util,ast
sys.path.insert(0,'tools/audit/seat')
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
new=load('tools/audit/seat/seat_gen.py','sg_new'); old=load(sys.argv[1],'sg_old')
for c in ['GoogleAntigravity.app/Contents/MacOS/x','/GoogleAntigravity.app/Contents/MacOS/x','Antigravity.app/Contents/MacOS/x','xAntigravity.app/Contents/MacOS/x','/a/Google  Antigravity.app/Contents/MacOS/x']:
    print('78',repr(c),'old',bool(old.SESSION_RE.search(c)),'new',new.is_session(c))
# 81: extract _nha_spec_lines from head entities via AST, old regex from PREV
src=open('tests/entities.py').read();t=ast.parse(src)
fn=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='_nha_spec_lines'][0]
ns={};exec(compile(ast.Module([fn],[]),'x','exec'),ns)
R=re.compile(r'git diff --quiet "\$BASE"\.\.\."\$HEAD" -- \\\n((?:[ \t]+\S+ \\\n)*[ \t]+\S+); then\n'r'\s+echo "nightly_ha=false"')
for s in ['git diff --quiet "$BASE"..."$HEAD" -- \\\na \\\n  b; then\n  echo "nightly_ha=false"','git diff --quiet "$BASE"..."$HEAD" -- \\\n  a \\\nb; then\n  echo "nightly_ha=false"']:
    m=R.search(s);print('81',repr(s[40:]),'old',m and m.group(1),'new',ns['_nha_spec_lines'](s))
