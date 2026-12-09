import sys, runpy
sys.path.insert(0, "tests/hastub"); sys.path.insert(0, "tests")
sys.argv=["doc_claims.py"]
g = runpy.run_path("tests/doc_claims.py", run_name="dc")
g["check_wood_mix_probe_text"]()
sys.exit(g["R"].close("wood mix probe text"))
