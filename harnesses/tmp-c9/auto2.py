import json, re, subprocess, os
us=json.load(open('tmp-c9/units.json'))
files=subprocess.check_output(['git','-C','wt','ls-files'],text=True).split()
base={os.path.basename(f) for f in files}
B=re.compile(r'(?<![\w/.-])([A-Za-z_][\w-]*\.(?:py|mjs|js|sh|yml|yaml|json|md|tsv|txt))(?![\w])')
for uid,line,kind,t in us:
    for m in B.finditer(t):
        n=m.group(1)
        if n not in base: print(line, uid.split('#')[1], n)
