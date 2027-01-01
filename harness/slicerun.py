"""Runs the R13-HOTFIX-LIVE-1 section of tests/features_actuation.py alone: earlier definitions, the power-feedback section's helpers, then every statement of it. Run from a tree's root."""
import ast,sys; sys.path[:0]=["tests","tests/hastub"]; sys.argv=["tests/features_actuation.py"]
P="tests/features_actuation.py"; B=ast.parse(open(P).read()).body; U=lambda n:ast.unparse(n)
sec=[i for i,n in enumerate(B) if U(n).startswith("R.section(")]; a=next(i for i in sec if "part 2: proportional power-feedback" in U(B[i])); z=next(i for i in sec if "R13-HOTFIX-LIVE-1" in U(B[i]))
G={"__name__":"__main__","__file__":P}; D=(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)
for i,n in enumerate(B):
    c=compile(ast.Module([n],[]),P,"exec")
    if i>=z and "CONT" in __import__("os").environ:   # another tree's code: say which statement cannot run, go on
        try: exec(c,G)
        except Exception as e: print("CANNOT RUN",n.lineno,U(n)[:60].replace(chr(10)," "),repr(e)[:70])
    elif i>=z or i<sec[0]: exec(c,G)
    elif i>=a and U(n).startswith(("R.check","sys.exit")): continue
    elif i>=a or isinstance(n,D) or isinstance(n,(ast.Assign,ast.AnnAssign)) and not any(isinstance(x,(ast.Call,ast.ListComp)) for x in ast.walk(n)):
        try: exec(c,G)
        except Exception as e:
            if i>=a: print("skipped",n.lineno,repr(e)[:80])
