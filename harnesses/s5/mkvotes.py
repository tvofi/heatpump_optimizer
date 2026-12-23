"""Builds votes.json and rows.tsv from run_base.tsv, run_main.tsv and the finder's logs. Run from this directory."""
import json, re, sys, collections
from pathlib import Path
tree = Path(sys.argv[1])
rep = json.load(open(tree / "dev/audit/rounds/round12/D6/s5/REPORT.json"))["findings"]
S = {s["n"]: s for s in json.load(open("sentences.json"))}
def tsv(p): return {int(r[0]): r for r in (l.rstrip("\n").split("\t") for l in open(p)) if r[0].isdigit()}
B, M = tsv("run_base.tsv"), tsv("run_main.tsv")
def logs(p): return {m[1]: (int(m[2]), m[3]) for m in (re.match(r"RESULT (\S+)=(\d+) sentences corrected=(\d*)", l) for l in open(p)) if m}
FB, FM = logs("runall_base.log"), logs("runall_main.log")
with open("rows.tsv", "w") as f:
    for n in sorted(S):
        am = "not_checked" if M[n][4] == "NC" else ("yes" if M[n][3] == "present" and M[n][4] == "HOLDS" else "no")
        f.write("\t".join([S[n]["id"], f"{S[n]['file']}:{S[n]['line']}", B[n][4], B[n][5][:220], am]) + "\n")
behaviour = {18: "tests/doc_claims.py", 39: "tools/policy/brief_lint.mjs", 40: "tools/policy/brief_lint.mjs", 43: "tools/policy/brief_lint.mjs",
             44: "tools/policy/brief_lint.mjs", 92: "tools/audit/worktree_gc.sh", 142: "tools/audit/seat/beat_jobs.py",
             153: "tools/audit/seat/cloud_relay.sh", 155: "tools/audit/seat/cloud_relay.sh"}
extra = {
 "D6-s5-03": "weakest holds: row 15 (D7's criteria is a decision file, not a *-criteria.md; the list may be read as the files only).",
 "D6-s5-09": "row 50 is a frontmatter glob, not a sentence: dead but without effect (dev/governance/** already covers the briefs).",
 "D6-s5-11": "a frontmatter glob matching nothing; dev/audit/README.md is listed beside it, so no behavioural effect.",
 "D6-s5-05": "finder's harness gives 12 of 13 here: row 38 needs git history the shallow checkout lacks.",
 "D6-s5-12": "finder's harness gives 49 of 54 here (shallow checkout). Rows 57 and 71, GONE in that replay, hold on tree evidence.",
}
votes = []
for f in rep:
    i = f["id"]; fn = f["evidence"]["command"].split("--file ")[-1].strip()
    ns = [n for n in sorted(S) if S[n]["id"] == i]
    hold = [n for n in ns if B[n][4] == "HOLDS"]; no = [n for n in ns if B[n][4] == "NOT"]; nc = [n for n in ns if B[n][4] == "NC"]
    mh = [n for n in ns if M[n][4] == "HOLDS" and M[n][3] == "present"]
    vote = "refute" if not hold else ("weaken" if no else "verify")
    br = [f"row {n} ({S[n]['file']}:{S[n]['line']}): {B[n][5][:140]}" for n in hold if n in behaviour]
    mods = sorted({behaviour[n] for n in hold if n in behaviour})
    y = "no" if not mh else ("yes" if len(mh) == len(hold) else "partly")
    votes.append(dict(id=i, seat="s5", vote=vote, severity="low", finder_number=f["evidence"]["value"], my_number=len(hold),
        metric_definition="ledger sentences of the document, asserted present by text_ledger.units_of, whose deciding code/file/executed behaviour (my own check) contradicts them and which no stated condition, date or fair reading rescues",
        method="run.py (c_a..c_d.py): one check per sentence on base and main; " + ("votes partial because some sentences do not hold" if no else "all checked sentences hold") + ("; " + extra[i] if i in extra else ""),
        rerun=dict(command=f["evidence"]["command"] + " (also run_all.sh for all documents)", result=f"base {FB[fn][0]}, main {FM[fn][0]}; load1 2.7 on a single re-take, thread_factor 1.00",
                   perturbation_result=f"--corrected -> {FB[fn][1]} (tautological: it subtracts the counted unit ids, so it moves whatever the tree says)"),
        attacks=[dict(attack="contention", outcome="counts; immune"),
                 dict(attack="null control / perturbation", outcome="--corrected is zero by construction; the replay prints the same line whether or not the sentence is false, so truth was re-decided per sentence here"),
                 dict(attack="real Home Assistant reach", outcome="developer documentation and dev tooling; no end-user path"),
                 dict(attack="dated or conditional reading", outcome="; ".join(f"row {n}" for n in no) + " fail on it or on a fair reading" if no else "none rescued a sentence"),
                 dict(attack="severity", outcome="low: a seat is misled at bounded cost; CI and code gates still decide")],
        sentences_total=len(ns), sentences_hold=len(hold),
        sentences_not_hold=[dict(where=f"{S[n]['file']}:{S[n]['line']}", quote=S[n]["sentence"], why=B[n][5]) for n in no],
        sentences_not_checked=[dict(where=f"{S[n]['file']}:{S[n]['line']}", quote=S[n]["sentence"], why=B[n][5]) for n in nc],
        still_at_main=y, still_at_main_detail=f"{len(mh)} of {len(hold)} holding sentences still hold at main",
        kind="both" if br else "text", behaviour_rows=br, owner_module=", ".join(mods)))
json.dump(votes, open("votes.json", "w"), indent=1)
for v in votes:
    print(v["id"][-2:], v["vote"], f"{v['my_number']}/{v['sentences_total']}", "f", v["finder_number"], v["still_at_main"], v["kind"])
print(collections.Counter(v["vote"] for v in votes), sum(v["my_number"] for v in votes))
