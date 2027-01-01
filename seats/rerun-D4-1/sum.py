import re,subprocess,sys
r=subprocess.run(sys.argv[1:],capture_output=True,text=True)
print(r.stdout,end=""); print(r.stderr,end="",file=sys.stderr)
v=dict(re.findall(r"^RESULT (dot_decimals_(?:da|de|fi|nb|sv))=(\d+)",r.stdout,re.M))
if len(v)==5: print(f"RESULT dot_decimals={sum(map(int,v.values()))} count")
sys.exit(r.returncode)
