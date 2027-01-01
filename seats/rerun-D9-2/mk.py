import json,os,shlex
h=os.environ["HOME"]
F=json.load(open(h+"/FINDINGS.json"))
def t(n,c): return f"bash $HOME/rerun-D9-2/tee.sh {n} {shlex.quote(c)}"
add={"D9-s3-01":" --add","D9-s3-02":" --factor 4","D9-s3-03":" --meter-steps","D9-s3-04":" 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"}
for x in F:
    i=x["id"]; c=x["evidence"]["command"]
    j={"run":t(i+"-run",c),"tolerance":x["evidence"].get("tolerance")}
    if i in add: j["perturb"]=t(i+"-pert",c+add[i])
    n=(x.get("null_control") or {}).get("command")
    if n: j["null"]=t(i+"-null",n)
    x["judge_batch"]=j
json.dump(F,open("INPUT.json","w"),indent=1,ensure_ascii=False)
