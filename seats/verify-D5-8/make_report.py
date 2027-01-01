"""Builds REPORT.md and REPORT.json from the saved outputs. Run from the baseline tree root: python3 make_report.py"""
import json,re,subprocess
from pathlib import Path
D=Path(__file__).parent; F=json.load(open(Path.home()/"FINDINGS.json")); V2=(D/"out/v2_comments.txt").read_text()
L1={}
def v1(n): return dict(re.findall(r"^RESULT (\S+?)=(\S+)",(D/"out/v1"/(n+".out")).read_text(),re.M))
led=v1("ledger"); meta=lambda r:f"load1={r['load1']}, thread_factor={r['thread_factor']}"
C1="comment units whose quoted words give a reader a wrong belief about the code as it stands, each read whole beside the code; loose wording, omissions and dated records not counted"
NOTE={
"04":"Not counted: two 'end of this file' placements, the 17.85 px against an 18 px ceiling, 'no recorded history' in a fixture that has none, 'two slots', 'only a key, never a graph' (positions are not a graph). Two sustained themes carry many units: 'both languages' where the card ships six, and the 92-unit margin that is now 52.",
"05":"Not counted: three surfaces, 'every page' with a read-only page skipped, 'and one entry', the fee page, two dated measurements, the guard the note itself says it removes, 're-derives', 'derived set' that the test does derive. The example holds: a partial run (the run stopped on an import error under my wrapper) already logged 37 WARNING records from five modules, so 'the one WARNING' is false; the finder's 1666 was not reproduced.",
"06":"The claim's 26 disagrees with its own evidence value and harness, both 27. Not counted: the 'PR 0' sequence and the phantom-test ordering note. Four units share one fact: merge_fastpath.py no longer reads inert_reads.",
"07":"Not counted: the completeness docstring that explains its own forward direction, and a census dated to a named commit.",
"08":"The claim's 14 disagrees with its own evidence value and harness, both 17. My stricter count is 14 by a different route: three above/below, 'through the next key' and signature units dropped.",
"09":"Not counted: the units fallback the controls also use.",
"10":"Not counted: 'wiring it in would make the suite run itself' (only its self-test is wired).",
"11":"Not counted: 'a 30-minute run'. Five sustained units describe the pre-fix fold defect in the present tense; the code subtracts in UTC.",
"12":"Three of eight not counted: payload resolution (same order, one fallback differs), a list that omits a third cell, a dated Playwright 1.49 measurement.",
"13":"All six hold; the importer count is four, not three.",
"14":"Not counted: 'the one place the Off mask is fitted'.",
"15":"Not counted: 'differs from auto' inside a sentence about the pre-boost days. Building both models gives 6.0 kW against 5.0 kW; four day pairs of nine are identical.",
"16":"Not counted: 'same tab switch'. Drivers call _onCardClick, _onPointerMove and _render, which the card still has.",
"17":"All five hold. Unit 4 is the comment half of D5-s8-03.",
"18":"All four hold.",
"19":"All four hold. Unit 3 is the comment half of D5-s8-01.",
"20":"Not counted: seal's refusal, which the docstring of seal qualifies.",
"21":"All three hold. Units 1 and 3 are the comment half of D5-s8-02.",
"22":"All three hold.",
"23":"One of two not counted: both harnesses do build the stub, through card_rig.mjs.",
"24":"Both hold: no workflow line names case_select or --cases. D5-s8-06 has a unit of the same root (the nightly's underscoped).",
"25":"Both hold; closure.is_inert(quality_scale.yaml) is False when called.",
"26":"Both hold; the first section is Batch D.",
"27":"Holds: MonthlySavingsSensor publishes a realised saving.",
"28":"Holds through the docstring's first line ('driven without a solve'); the quoted words alone speak of another script's solves and are weaker evidence.",
"29":"Holds: the copy is in the tree.",
"30":"Holds: measure() returns four values.",
}
def seam(r):
    p=subprocess.run(["bash","-c",r],capture_output=True,text=True); return p.stdout.strip().splitlines()
votes=[]
for f in F:
    k=f["id"][-2:]; base={"id":f["id"],"severity":"low"}
    if k=="01":
        a,b=v1("delivery_gate"),v1("delivery_gate.P"); s=seam(f["seam_rule"])
        base.update(vote="verify",value=4,metric_definition="windows git log cannot read, of four, for which the real CLI with --require-rows exits 0",
        method="Finder's harness and --perturb re-run; then the unpatched CLI as a subprocess in throwaway repositories, with the stamp's flags and a fourth cell, GIT_DIR gone (v2_bugs.py 01).",
        reproduced=f"{a['fail_open']} cells, {b['fail_open']} under --perturb, null exits 1; {meta(a)}",independent_value="4 of 4 windows exit 0; null (readable, one unrowed merge) exits 1",
        attacks="Patched harness? The unpatched CLI fails open too. Reach: stamp.py is the only live caller; it passes a tag it has just read VERSION from and a HEAD it has resolved and compared with origin/main, so bad refs cannot come from it. What is left is a hand-run CLI or git failing between those reads and this one. A household meets nothing; a release could be stamped with unrowed merges only in that narrow case, hence low. Same root as unit 3 of D5-s8-19.",
        reachable="developer tool only; by hand yes, through stamp.py only when git itself fails mid-run",**{"class":"N-silent-zero","seam_rule_enumerates":f"partly: {len(s)} line(s), finds stdout reads of subprocess.run in this file but not whether the status is checked"})
    elif k=="02":
        a,b=v1("cycle_starts"),v1("cycle_starts.P"); s=seam(f["seam_rule"])
        base.update(vote="verify",value=0,metric_definition="calls of optimizer._lbfgsb_run, over the lane's five labels, whose caller is named _multi_start_minimize",
        method="Finder's harness and --perturb re-run; then the lane's own measure() on all five labels with pauses tallied by call site, and one production pause removed (v2_bugs.py 02).",
        reproduced=f"{a['counted_starts']} counted of {a['real_starts']} real starts; {b['counted_starts']} under --perturb, where the worst cycle reads got=8 floor=13; {meta(a)}",
        independent_value="0 starts counted on all five labels; slack (got minus floor) 2, 3, 2, 2, 2",
        attacks="One-label artefact? No, 0 on each of five labels. Test gap: deleting the GIL pause `_time_mod.sleep(0.002)` in custom_components/heatpump_optimizer/optimizer.py (_solve_with_dhw, line 5502) leaves the real_yields row green on all five labels (7/6, 9/7, 8/7, 7/6, 8/7); I read only that row, not the `yields` row or the rest of the suite. The documented floor is not met by production either, so the fix is the description or the count, not more pauses. Consequence: a small loss of GIL yielding could land unseen by this row; no household effect today. Same root as units 1 and 3 of D5-s8-21.",
        reachable="yes, run by tests/run.sh's fast lane; it measures through FakeHass, but the counts are of production solver calls",**{"class":"N-structure-blind","seam_rule_enumerates":f"yes for this file ({len(s)} lines: both name-keyed counters); it does not look at other tests"})
    elif k=="03":
        a,b=v1("pragma_pattern"),v1("pragma_pattern.P"); s=seam(f["seam_rule"])
        base.update(vote="verify",value=4,metric_definition="spellings, of six probed, that coverage 7.18.0 itself excludes from a module's statements and count_pragmas() does not count",
        method="Finder's harness and --perturb re-run; then the real coverage 7.18.0 run on a module with one statement per spelling, against count_pragmas() on the same file (v2_bugs.py 03).",
        reproduced=f"{a['uncounted']} of 5 spellings, {b['uncounted']} under --perturb, null {a['null_counted']}; {meta(a)}",independent_value="4 of 6 uncounted (the finder's three and '# PRAGMA NO COVER'); the plain-comment null is neither excluded nor counted",
        attacks="Pinned literal instead of the package? The installed package behaves the same. Live today? 0 production lines use an uncounted spelling, so the cap is right now and the gap is latent: a mistyped or deliberate pragma would leave the denominator without moving the cap. Low. Same root as unit 4 of D5-s8-17.",
        reachable="latent: 0 occurrences in production at the baseline; a new line could use it",**{"class":"N-structure-blind","seam_rule_enumerates":f"yes ({len(s)} lines), it lists the pattern and its users"})
    elif k=="31":
        a,b=v1("mech"),v1("mech.P"); m=re.search(r"c5_over_40=(\d+) units in (\d+) files",V2); m60=re.search(r"c5_over_60=(\d+)",V2)[1]
        base.update(vote="verify",value=int(m[1]),metric_definition="comment units with a sentence of more than 40 tokens that hold a word character, split by the verifier's own splitter",
        method="Finder's harness and --perturb-split re-run; own splitter and word count over the same 33 files (v2_comments.py).",
        reproduced=f"{a['c5_units']} units, {b['c5_units']} under --perturb-split; dropping tests/mutation_table.py leaves 86; {meta(a)}",independent_value=f"{m[1]} units in {m[2]} files at 40 words; {m60} units at 60 words",
        attacks="Splitter artefact? A different splitter moves the count by ten and keeps the same leading files. Concentration: tests/mutation_table.py alone holds 60. Reading cost only; no behaviour, so low.",
        reachable="developer reading only",**{"class":"N-comment-style","seam_rule_enumerates":"yes within the seat's 33 files; other files need the same script with another cell list"})
    else:
        p=f["files"][0]; n=int(led[f"false_units[{p}]"]); m=re.search(rf"v2_false\[{re.escape(p)}\]=(\d+) of (\d+); probes (\S+)",V2); mine=int(m[1]); per=v1("ledger.P."+p.replace("/","_")); r=len(seam(f["seam_rule"]))
        base.update(vote="verify" if mine/n>=.8 else "weaken",value=mine,metric_definition=C1,
        method="Finder's harness and --perturb re-run; every unit read whole beside the live code at each cited line; the contradiction of the units named in v2_comments.py's PROBES re-derived by executing or parsing the code, without the finder's anchors.",
        reproduced=f"{n} units, {per['false_total']} under --perturb; {meta(led)}",independent_value=f"{mine} of {n} units; own probes holding {m[3]}",
        attacks=NOTE[k]+" The perturbation cuts the quoted words, so it shows that the count follows the text, not that the words are false; the reading and the probes carry that. Consequence: a developer is misled when editing this file; no household effect and no check changes, so low.",
        reachable="developer reading only; no runtime path",**{"class":"I5","seam_rule_enumerates":f"no: it prints the finder's own {r} recorded rows, so it cannot find a new false comment"})
        if base["vote"]=="weaken": base["attacks"]="Severity stays low, the lowest grade; the count is what I weaken. "+base["attacks"]
    votes.append(base)
MISS=dict(ledger="dev/audit/rounds/round13/D5/s8/LEDGER.tsv",seat="D5-s8",seed=13,drawn=30,false=1,unsupported=1,miss_rate="2/30",
 rows=[dict(unit="tests/config_flow_steps.py#1c3833aebf",line=12771,verdict="false",why="names a 'duplicate slot' case; the submit under it shares slot A with external_heat and slot B with the hybrid source, and no two slots share an entity"),
       dict(unit="tests/mutation_table.py#1dc9188972",line=323,verdict="unsupported",why="'94 of 98 profiled inventory seconds' has no recorded source beside it; the rest of the unit is true")])
(D/"REPORT.json").write_text(json.dumps({"unit":"verify-D5-8","votes":votes,"ledger_sample":[MISS],"leads":MISS["rows"][:1]},indent=1,ensure_ascii=False)+"\n")
o=["# verify-D5-8, round 13","","Machine: 4-core Linux cloud container, Python 3.14. All numbers are counts. V1 outputs are in `out/v1/`, V2 in `out/`.","",
"Scripts: `v1_rerun.sh` (finder's harnesses), `v2_bugs.py` (01 to 03), `v2_comments.py` (04 to 31), `packets.py` (the evidence read per unit), `sample30.py` (the ledger sample). `warn.py` is the partial WARNING count of D5-s8-05; its run ended on an import error.",""]
for v,f in zip(votes,F):
    o+=[f"## {v['id']}: {v['vote']} ({v['severity']})","",f["title"],"",*(f"- {a}: {v[b]}" for a,b in (("My number","independent_value"),("Reproduced","reproduced"),("Metric","metric_definition"),("Method","method"),("Attacks","attacks"),("Reachable","reachable"),("Class","class"),("Seam rule enumerates","seam_rule_enumerates"))),""]
o+=["## Ledger sample (D5-s8, seed 13, 30 `true` rows)","","Miss rate 2 of 30: one false, one unsupported. The rows drawn are in `out/sample30.txt`.",""]+[f"- {r['unit']} (line {r['line']}), {r['verdict']}: {r['why']}" for r in MISS["rows"]]+["","Lead: the false row above.",""]
(D/"REPORT.md").write_text("\n".join(o))
import collections; print(collections.Counter(v["vote"] for v in votes)); print([(v["id"][-2:],v["vote"],v["value"],v["seam_rule_enumerates"][:40]) for v in votes])
assert all(str(x).strip() for v in votes for x in v.values()) and len(votes)==31
