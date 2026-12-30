"""usage: blas_names.py <tree>  Synthetic libraries of every packaging name; which does the in-package finder bind and which does threadpoolctl."""
import ctypes, os, subprocess, sys, tempfile, json, importlib.util
T=sys.argv[1]
spec=importlib.util.spec_from_file_location("fg",T+"/custom_components/heatpump_optimizer/fd_gradient.py"); fg=importlib.util.module_from_spec(spec); sys.modules["fg"]=fg; spec.loader.exec_module(fg)
import threadpoolctl as t
d=tempfile.mkdtemp(prefix="blas-")
CASES=[("numpy wheel","libscipy_openblas64_-aa.so","scipy_openblas%s64_"),("scipy wheel","libscipy_openblas-bb.so","scipy_openblas%s"),
("alpine/debian system","libopenblasp-r0.3.30.so","openblas%s"),("ILP64 64_ suffix","libopenblas64_-cc.so","openblas%s64_"),
("ILP64 _64 suffix","libopenblas_64.so.0","openblas%s_64"),("path with a space","my venv/libopenblas-dd.so","openblas%s"),
("Debian alternatives name","libblas.so.3","openblas%s"),("system cblas+lapack merged","libflexiblas.so.3",None)]
for i,(name,f,pat) in enumerate(CASES):
    p=os.path.join(d,str(i),f); os.makedirs(os.path.dirname(p))
    if pat: g,s=pat%"_get_num_threads",pat%"_set_num_threads"
    else: g,s="flexiblas_get_num_threads","flexiblas_set_num_threads"
    extra="".join(f"char*{pat%q}(void){{return \"OpenBLAS 0.3.30\";}}" for q in ("_get_config","_get_corename")) if pat else "int flexiblas_get_current_backend(char*b,int n){b[0]=0;return 0;} int flexiblas_list(char*b,int n,int i){return 0;} int flexiblas_list_loaded(char*b,int n,int i){return 0;} void flexiblas_get_version(int*a,int*b,int*c){*a=3;*b=*c=0;}"
    extra+=f"int {(pat%'_get_parallel')}(void){{return 1;}}" if pat else ""
    open(p+".c","w").write(f"static int n=4;int {g}(void){{return n;}} void {s}(int k){{n=k;}} {extra}")
    subprocess.check_call(["gcc","-shared","-fPIC","-o",p,p+".c"]); ctypes.CDLL(p)
    ours=any(h.path.startswith(os.path.join(d,str(i))) for h in fg._discover_handles())
    theirs=any(x["filepath"].startswith(os.path.join(d,str(i))) for x in t.threadpool_info())
    print(f"{name:32s} in-package={ours!s:5} threadpoolctl={theirs}")
