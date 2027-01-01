"""build_report.py: writes REPORT.json and REPORT.md from out/units.json, out/mech.json, judgements.tsv and the measured numbers below. Run: python3 $HOME/verify-D5-10/build_report.py"""
import json,os,re,collections
V=os.path.dirname(os.path.abspath(__file__)); F=json.load(open(os.path.expanduser("~/FINDINGS.json"))); R=[r for r in json.load(open(V+"/out/units.json")) if r["state"]!="holds"]
J=dict(l.rstrip("\n").split("\t") for l in open(V+"/judgements.tsv") if l[0]!="#"); mech={m[0]:m for m in json.load(open(V+"/out/mech.json"))}
def stands(u): return not any(k in u for k in J)
GM="1198 guard pins, 116 optimality checks"
S=json.load(open(V+"/special.json")); votes=[]
SEAM="no: the rule re-reads the finder's recorded table. A false citation planted in tests/guard_pins.py left its count at 116 (out/v3-seams.txt), and my draw of 30+30 'true' ledger rows holds 1+2 false sentences; so it lists this file's known units, not every false one"
for x in F:
    i=x["id"]
    if i in S: votes.append({"id":i,**S[i]}); continue
    f=re.search(r"--file (\S+)",x["evidence"]["command"])[1]; n=x["evidence"]["value"]
    us=[r for r in R if r["file"]==f and not(i!="D5-s10-05" and r["uid"].endswith(("1524fb6a39","493890590e")) and "web-" in f)]
    us=list({(r["uid"]):r for r in us}.values()); ok=[r for r in us if stands(r["uid"])]; no=[r for r in us if not stands(r["uid"])]; k=len(ok); ks=collections.Counter(r["kind"] for r in us)
    vote="verify" if k==n else("refute" if k==0 else "weaken"); dist=", ".join(f"{b} {a}" for a,b in sorted(ks.items()))
    at=(f"Refute-first over all {n} units ({dist}): "+("dropped "+"; ".join(f"{r['uid'][-10:]}: {next(w for s,w in J.items() if s in r['uid'])}" for r in no) if no else "no unit fell")+". "
        +("Strongest kept: "+"; ".join(f"{r['uid'].split('#')[1]} (line {r['unit']['line']}): {((r['ledger'] or ['']*7)[6] or r['want'])[:230]}" for r in ok[:3]) if ok else "")
        +(". Consequence: a comment or message of a developer script misleads its reader; no plan, actuator or gate verdict changes, so low is the most it can be. The finder's harness only tests that quoted wording and a quoted code line both exist, so its number cannot show falsity by itself; the reading above does."))
    votes.append(dict(id=i,vote=vote,severity="low",value=k,metric_definition=f"units of {f}, among the finder's {n}, that I hold false or unresolvable against the code they sit on (C1/C2), after trying to read each as true",
      method=f"build_units.py joins unit text and code; mech_units.py re-measures line, name and path units with its own rule; the wording units were read against the code, helpers fetching the code lines and the verifier deciding disputed ones (judgements.tsv)",
      attacks=at,reproduced=f"{n} units by claims.py --file {f}; 0 under --perturb; load1 2.51, thread_factor 1.000 (a count)",independent_value=f"{k} of {n} units",reachable=("developer tooling only: not loaded by Home Assistant, no household path"),**{"class":"I5"},seam_rule_enumerates=SEAM))
    assert len(us)==n,(i,len(us),n)
json.dump(dict(unit="verify-D5-10",votes=votes),open(V+"/REPORT.json","w"),indent=1,ensure_ascii=False)
c=collections.Counter(v["vote"] for v in votes); tot=sum(v["value"] for v in votes if v["id"] not in S)
with open(V+"/REPORT.md","w") as o:
    o.write(f"# verify-D5-10: 51 findings of D5-s10\n\nVotes: {dict(c)}. File findings: {tot} of 326 units stand.\n\n"+open(V+"/PREFACE.md").read()+"\n")
    for v in votes: o.write(f"\n## {v['id']}: {v['vote']} ({v['severity']})\n\n"+"".join(f"- {k}: {v[k]}\n" for k in("value","metric_definition","method","reproduced","independent_value","attacks","reachable","class","seam_rule_enumerates")))
print(c,tot)
