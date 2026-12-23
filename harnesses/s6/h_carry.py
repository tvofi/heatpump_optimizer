#!/usr/bin/env python3
"""Drive carry_audit.py to decide each quoted sentence of D5-s6-03. usage: python3 out/h_carry.py TREE_ROOT"""
import sys, io, re, contextlib, subprocess
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
sys.path[:0] = [str(root/"tools/audit"), str(root/"tools/audit/seat")]
import carry_audit as C, roster_lib as R
src = (root/"tools/audit/carry_audit.py").read_text()
norm = lambda s: " ".join(re.sub(r"(?m)^\s*#\s?", "", s).split())
def has(q): return norm(q) in norm(src)
def show(k, q, obs): print(f"{k} present={has(q)} :: {obs}")
V = "Fix review: {} abcdef1234567\n\n{}"
fl = lambda t, v: [(i["why"], i["text"][:40]) for i in C.items(t, v) if i["flagged"]]
show("46bb-a", "fenced code and HTML comments dropped", "body with multi-line comment -> " + str(fl("## Forward-carry\n\n<!--\n- hidden finding\n-->\n", False)))
show("46bb-b", "elsewhere, an item whose heading or first words match LEAD", "non-LEAD body item flagged -> " + str(fl("## Summary\n\nCarry 1: not done in this pull request.\n", False)))
ld = src[src.index("def load_dests("):src.index("# ---------------------------------------------------------------- the audit")]
show("46bb-c", "with no --roster-ref, also one open on the round's roster branch", "load_dests round-branch condition: " + re.search(r"if rref and .*", ld).group(0))
show("46bb-d", "dismissed: a reason of two words or more", "check('dismissed:a b')=" + str(C.Dests({"groups": []}, set()).check("dismissed:a b")[0]))
d = C.Dests({"groups": []}, {5})
body = "## Forward-carry\n\n- x leaks. Carry: #99\n\nCarry: #5 (item {}, supersedes #99)\n"
iid = [i for i in C.items(body.format("00000000"), False) if i["flagged"]][0]["id"]
res = C.audit(body.format(iid), [], d)
show("46bb-e", "Every marker naming an item adds its destinations, and each must hold", "superseded invalid #99 -> statuses " + str([r["status"] for r in res["rows"]]))
# drift
G = {"A": {"groups": [{"group": "G1", "carry": ["c1"], "brief": "bbb"}, {"group": "G2", "brief": "zzz"}]}, "B": {"groups": [{"group": "G2"}]}}
orig = R.show_roster; R.show_roster = lambda repo, ref: G[ref]
out = C.roster_drift(root, ["A", "B"]); R.show_roster = orig
show("fe54", "A carry or brief the first roster ref holds that a later one lacks", f"later lacks group G1 (brief+carry) and G2's brief -> {out}")
def git(a):
    if a[0] == "ls-tree": return 0, "dev/programme/rosters/round12.json\n"
    if a[0] == "rev-parse": return 1, ""
    return 0, ""
show("e6df", "never main's copy", f"default_roster_ref with round ref absent -> {R.default_roster_ref(git)[0]}")
pre = (root/"tools/pr/prepr.sh").read_text()
show("855", "copies this file with roster_lib.py alone", "prepr cp line: " + next((l.strip() for l in pre.splitlines() if "cp " in l and "carry_audit.py" in l and "roster_lib.py" in l), "not found"))
tracked = [str(p.relative_to(root)) for p in root.rglob("own.py")]
show("2565", "(the sweep's own.py)", f"files named own.py in tree: {tracked}")
js = (root/"tools/policy/policy_lint.mjs").read_text()
js_src = """const s=require('fs').readFileSync(process.argv[1],'utf8').split('\\n');
eval(['FRICTION_ID','FRICTION_BULLET_RE','FRICTION_OPENS_RE','FRICTION_NEAR_MISS_RE'].map(n=>s.find(l=>l.startsWith('const '+n+' =')).replace('const','var')).join('\\n'));
console.log([FRICTION_BULLET_RE,FRICTION_OPENS_RE,FRICTION_NEAR_MISS_RE].map(r=>r.test('*.py: unclear: leaks')).join(' '))"""
res_js = subprocess.run(["node", "-e", js_src, str(root/"tools/policy/policy_lint.mjs")], capture_output=True, text=True)
show("1d05", "Every line policy_lint.mjs `frictionEntries` (the grammar's owner) opens an entry on opens an item here too", "line '*.py: unclear: leaks' | js bullet/opens/near-miss: " + res_js.stdout.replace("\n", "; ") + res_js.stderr[:200] + f"| FRICTION_OPENS={bool(C.FRICTION_OPENS.match('*.py: unclear: leaks'))} BULLET={bool(C.BULLET.match('*.py: unclear: leaks'))}")
show("b688", "NONBLOCK flags a verdict item wherever it says so", "merge ## Summary 'x, non-blocking' -> " + str(fl(V.format("merge", "## Summary\n\n- the guard is loose, non-blocking.\n"), True)) + " ; ## Findings -> " + str(len(fl(V.format("merge", "## Findings\n\n- the guard is loose, non-blocking.\n"), True))))
show("563c", "A verdict section heading that makes every item under it a note", "; ".join(f"{v} '## {h}' -> {len(fl(V.format(v, '## '+h+chr(10)*2+'- the guard is loose.'+chr(10)), True))} flagged" for v, h in (("blocked","Residuals"),("merge","Open residuals"),("merge","Residuals"),("blocked","Notes"))))
dc = (root/"tests/doc_claims.py").read_text()
show("9aba", "a fence, as tests/doc_claims.py reads one", f"doc_claims '~~~' fence reads: {len(re.findall(r'startswith.*~~~|\\^~~~|[(|]~~~', dc))}; items() on ~~~-fenced finding -> {fl('## Forward-carry'+chr(10)*2+'~~~'+chr(10)+'- leak'+chr(10)+'~~~'+chr(10), False)}")
# never a crash
o = C.load_dests
def boom(*a, **k):
    if sys._getframe(1).f_code.co_name == "dests_out": raise SystemExit("planted")
    return o(*a, **k)
C.load_dests = boom
try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): C._self_test()
    r = "self-test completed"
except BaseException as e: r = f"self-test raised {type(e).__name__}: {e}"
C.load_dests = o
show("c996", "a crash names no check", "load_dests refusing -> " + r[:150])
show("2818", "The carve-out frees the check's own clause, never its sentence", "## Findings '- nightly-status is not a required check, and it is not blocking.' -> " + str(fl(V.format("merge", "## Findings\n\n- nightly-status is not a required check, and it is not blocking.\n"), True)) + "; same under ## Evidence -> " + str(fl(V.format("merge", "## Evidence\n\n- nightly-status is not a required check, and it is not blocking.\n"), True)) + f"; 'required check' in non-self-test source: {'required check' in src[:src.index('def _self_test')]}")
