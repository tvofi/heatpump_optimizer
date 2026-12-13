import re,sys,yaml,pathlib
root=pathlib.Path(sys.argv[1])
src=(root/"tests/entities.py").read_text()
m=re.search(r"_PT_JOB_CANON = _yaml\.safe_load\(r'''(.*?)'''\)",src,re.S)
canon=yaml.safe_load(m.group(1))
job=yaml.safe_load((root/".github/workflows/tests.yml").read_text())["jobs"]["graders-head-copy"]
print(root.name, "MATCH" if canon==job else "MISMATCH", [ (i) for i,(a,b) in enumerate(zip(canon.get("steps",[]),job.get("steps",[]))) if a!=b])
