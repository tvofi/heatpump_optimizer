import json,os
h=os.environ["HOME"]
f=json.load(open(h+"/FINDINGS.json"))
E="env NODE_PATH=/usr/local/lib/node_modules_global HPO_PY=$HOME/venv-ci/bin/python3 PYTHON=$HOME/venv-ci/bin/python3 HPO_PLANDATA=/tmp/rerun-d4/plandata.json node dev/audit/rounds/round13/D4/"
S="env NODE_PATH=/usr/local/lib/node_modules_global HPO_PLANDATA=/tmp/rerun-d4/plandata.json python3 $HOME/rerun-D4-1/sum.py node dev/audit/rounds/round13/D4/s1/copy.mjs"
def jb(run,pert,metric,tol,null=None):
    d={"run":run,"perturb":pert,"metric":metric,"tolerance":tol}
    if null: d["null"]=null
    return d
def tw(n,m,tol):
    c=E+f"s1-twin/{n}.mjs"; return jb(c,c+" --perturb",m,tol,c)
M={"D4-s1-01":jb(E+"s1/slot_cuts.mjs",E+"s1/slot_cuts.mjs --perturb","cut_rows","exact",E+"s1/slot_cuts.mjs"),
"D4-s1-02":jb(S,S+" --perturb tile","dot_decimals","exact"),
"D4-s1-03":jb(E+"s1/drift_reach.mjs",E+"s1/drift_reach.mjs --unfold","picker_open_filtered.setup-picker","exact",E+"s1/drift_reach.mjs"),
"D4-s1-04":jb(E+"s1/copy.mjs",E+"s1/copy.mjs --perturb covers","de_lowered","exact"),
"D4-s1-71":tw("advisor_unpriced_overflow","max_btn_overflow_px","±1"),
"D4-s1-72":tw("html_target_floor_gaps","violations_fine","exact"),
"D4-s1-73":tw("savings_table_overflow","total_whole_body_scroll_cells","exact"),
"D4-s1-74":tw("wi_field_overflow","max_overflow_px","±1"),
"D4-s1-75":tw("chart_secondary_line_contrast","below_3_count","exact")}
for x in f: x["judge_batch"]=M[x["id"]]
json.dump(f,open(h+"/rerun-D4-1/INPUT.json","w"),indent=1,ensure_ascii=False)
