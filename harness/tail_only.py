"""tail_only.py <tree> <first line>: tests/features_model.py from a section to its end, on the file's own imports and definitions; the file is not changed.
Top-level statements before the section are run only where they are imports, functions or classes."""
import sys,os,ast,traceback
os.chdir(sys.argv[1]); first=int(sys.argv[2]); sys.path[:0]=['tests','tests/hastub','custom_components']
p=os.path.abspath('tests/features_model.py'); T=ast.parse(open(p).read()); g={'__name__':'__main__','__file__':p}
lost=[]; sys.argv=[p]
def run(n): exec(compile(ast.Module([n],[]),p,'exec'),g)
for n in T.body:
    if n.lineno<first:
        if n.lineno<200 or isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)):
            try: run(n)
            except Exception as e: lost.append((n.lineno,repr(e)[:80]))
    else:
        try: run(n)
        except SystemExit as e: print('exit',e.code)
        except Exception as e: print('RAISED at',n.lineno,repr(e)[:200])
print('not loaded before the section:',len(lost))
