import sys, subprocess
from pathlib import Path
ns={}; exec(open("/root/rev/pycfns.py").read(), ns)
base=Path("/root/rev/wt/tools/audit/seat/verify_eight.py").read_text()
old_ve=subprocess.check_output(["git","-C","/root/rev/wt","show","69dce95ccd5a17a235f34540ba74b48666cd1e88:tools/audit/seat/verify_eight.py"],text=True)
W='                with mt.source_swapped(ec, "".join(lines)):\n'
assert W in base
muts={
 "null": base,
 "V1 revert to reviewed head": old_ve,
 "V2 extra bare write before with": base.replace(W, '                ec.write_text("".join(lines))\n'+W),
 "V3 nullcontext instead of source_swapped": base.replace("mt.source_swapped(ec, \"\".join(lines))","contextlib.nullcontext(ec)"),
 "V4 worker renamed": base.replace("def worker()","def work()").replace("target=worker","target=work"),
 "V5 run moved outside the with (pass inside)": base.replace(W, W+'                    pass\n'),
}
for k,s in muts.items():
    p=Path("/root/rev/mut/verify_eight.py"); p.write_text(s)
    got=[ns["_pyc_wiring"](f) for f in ns["_pyc_fns"](p,"worker","run")]
    ok = got==[(True,[])]
    print(f"{k}: seat={got} -> check {'PASSES' if ok else 'FAILS (killed)'}")
