"""v02_vacuous_scan.py: own count for D5-s10-02. Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-10/v02_vacuous_scan.py
Metric: hasattr/getattr-with-default guards in tests/*.py whose literal name occurs as a WORD nowhere in custom_components/**/*.py (text, comments included), plus pins assigned a bare True.
Differs from the finder's: text search over production, every test script, no import of the modules. Control: the same guards on names that do exist are printed as a count."""
import ast,re,glob,collections
prod="\n".join(open(f).read() for f in glob.glob("custom_components/heatpump_optimizer/**/*.py",recursive=True))
words=set(re.findall(r"\w+",prod)); tot=collections.Counter()
for f in sorted(glob.glob("tests/*.py")):
    src=open(f).read(); t=ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in("hasattr","getattr") and len(n.args)>=2 and isinstance(n.args[1],ast.Constant) and isinstance(n.args[1].value,str) and (n.func.id=="hasattr" or len(n.args)==3) and isinstance(n.args[0],ast.Name) and len(n.args[0].id)<=4:
            k=n.args[1].value in words; tot[f,k]+=1
            if not k: print("ABSENT",f,n.lineno,n.args[0].id,n.args[1].value)
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.value,ast.Constant) and n.value.value is True and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id in("out","checks"):
            key=ast.unparse(n.targets[0].slice); later=src.count(key); tot[f,"True"]+=1; print("TRUE",f,n.lineno,key,"occurrences",later)
print(dict(tot))
g="tests/guard_pins.py"
print(f"RESULT absent_guards_guard_pins={tot[g,False]} guards\nRESULT bare_true_guard_pins={tot[g,'True']} pins\nRESULT absent_guards_all_tests={sum(v for (f,k),v in tot.items() if k is False)} guards\nRESULT control_present_guards={sum(v for (f,k),v in tot.items() if k is True)} guards")
