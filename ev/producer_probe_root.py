import json,subprocess,sys,tempfile,re
from pathlib import Path
wt=Path(sys.argv[1]); R=wt/"tools/audit/seat/mutant_router.py"
sys.path.insert(0,str(wt/"tests")); import mutation_table as m
def go(text,*a,name="i.txt"):
    f=tmp/name; f.write_text(text)
    p=subprocess.run([sys.executable,"-I",str(R),str(f),"--repo-root",str(repo),"--format","json",*a],capture_output=True,text=True)
    d=json.loads(p.stdout) if p.returncode==0 else None
    return p.returncode,(d["summary"] if d else None),[(s["line"],s["kind"],s["old"]) for b in d["briefs"] for s in b["survivors"]] if d else p.stderr[:900]
def show(n,r): print("##",n);print("  rc",r[0]);print("  ",r[1]);print("  ",r[2])
with tempfile.TemporaryDirectory() as t:
    tmp=Path(t);repo=tmp/"repo";mod="custom_components/heatpump_optimizer/a.py"
    (repo/mod).parent.mkdir(parents=True)
    src="def f(x, y):\n    if x < 3 and y:\n        return x\n    return y\n"
    (repo/mod).write_text(src)
    sites=m.anchor_sites(src,list(m.candidates(m.ROOT/mod,m.LISTED,src)))
    print("sites",[(s["line"],s["kind"]) for s in sites])
    show("P1 control: two live kinds, one line, none triaged",go(f"  LIVES {mod}:2 GUARD_OFF\n  LIVES {mod}:2 CMP_BOUND\n    {mod}:2 GUARD_OFF: if x < 3 and y:\n    {mod}:2 CMP_BOUND: if x < 3 and y:\n"))
    show("P1 only CMP_BOUND triaged; GUARD_OFF still a gap",go(f"  LIVES {mod}:2 GUARD_OFF\n  LIVES {mod}:2 CMP_BOUND\n    {mod}:2 GUARD_OFF: if x < 3 and y:\n    {mod}:2 CMP_BOUND: if x < 3 and y:  [triaged equivalent]\n"))
    rest=f"  LIVES {mod}:2 GUARD_OFF\n  ok    {mod}:3 RETURN_DEL  -- killed\n\n  1 survivor(s) of 2 evaluated = 50.0%, cap 40.0%\n    {mod}:2 GUARD_OFF: if x < 3 and y:\n"
    show("P2 table rows only (control)",go(rest))
    show("P2 the table's own stdout, header+verdict lines as main() prints",go("MUTATION TABLE -- scope changed: 1 file\n  2 mutant(s) over 1 file(s); \n"+rest+"\nMUTATION TABLE BREACHED\n"))
    show("P2 SKIP row (mark 'SKIP ')",go(f"  SKIP  {mod}:3 RETURN_DEL  -- skip-budget\n"))
    show("P3 stale line: GUARD_OFF at line 4, which has no such site",go(f"{mod}:4 GUARD_OFF\n"))
    s=next(s for s in sites if s["kind"]=="GUARD_OFF")
    d=repo/"tests/mutation_ledger/survivor_triage";d.mkdir(parents=True)
    (d/"x.json").write_text(json.dumps({"anchor":s["anchor"],"verdict":"equivalent","old":s["old"]}))
    show("P4 control: ledger-equivalent as survivors.txt",go(f"{mod}:2 GUARD_OFF\n"))
    show("P4 same site as mutant_run --diff prints it",go(f"SURVIVED {mod}:2 GUARD_OFF  if False:\n"))
    show("P5 FORKCAP / HAND-OWED / spec-name lines",go(f"SURVIVED NULL\nSURVIVED ret_hi\nFORKCAP {mod}:2 GUARD_OFF  if False:\nHAND-OWED {mod}:2 LINE_REVERT  x\n"))
