"""usage: drive_scan.py <text_ledger.py> <repository>: the scanner on three strings, then on every tracked .js, .mjs and .sh file of this head"""
import importlib.util,subprocess,sys
p,root=sys.argv[1:3]; s=importlib.util.spec_from_file_location("t",p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
for name,src,want in (("escaped newline",'a = "x\\\ny";\n// c\n',3),("broken string",'a = "x\ny";\n// c\n',3),("plain (null)",'a = "x";\n// c\n',2)):
    print("  ",name,"reported line",m.scan_c_like(src,False)[0][0][0],"true",want)
n=bad=0; files=set()
for f in subprocess.check_output(["git","-C",root,"ls-files","*.js","*.mjs","*.sh"],text=True).splitlines():
    t=subprocess.run(["git","-C",root,"show",f"6dd7579000d7:{f}"],capture_output=True,text=True,errors="replace").stdout; L=t.splitlines()
    for ln,_,b in m.scan_c_like(t,f.endswith(".sh"))[0]:
        n+=1
        if ln<1 or ln>len(L) or b.splitlines()[0].strip() not in L[ln-1]: bad+=1; files.add(f)
print("  tree units",n,"mislocated",bad,"files",sorted(files)[:4])
