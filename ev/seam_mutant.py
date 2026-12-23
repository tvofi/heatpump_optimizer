import sys,pathlib,tempfile,importlib.util
W=pathlib.Path("/root/wt"); L='            SEAM_MAP_FILE = tmp_path / "tests" / "seam_map.json"\n'
t=(W/"tests/structure.py").read_text(); i=t.index("def measure_at_rev"); assert t.count(L,i)>=1
sys.path.insert(0,str(W/"tests"))
for name,src in (("head",t),("mutant",t[:i]+t[i:].replace(L,"",1))):
    f=pathlib.Path(tempfile.mkdtemp())/"s_mut.py"; f.write_text(src)
    sp=importlib.util.spec_from_file_location("s_"+name,f); m=importlib.util.module_from_spec(sp); sys.modules["s_"+name]=m; sp.loader.exec_module(m)
    m.REPO_ROOT=W; m.PACKAGE_DIR=W/"custom_components/heatpump_optimizer"; m.SEAM_MAP_FILE=W/"tests/seam_map.json"
    r,e=m.measure_at_rev("2b6c5b876e"); print(name,"seam_cut_total at 2b6c5b876e:",r and r["seam_cut_total"],(e or "")[:160])
