"""Reviewer-built: mutants of the lines 145018f7..1f907121 adds, judged by unsettled_row_self_check().
usage: mutants.py <clone> [<clone> ...]   (disposable clones at the head; one mutant at a time in each)"""
import pathlib, queue, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cl = queue.Queue(); [cl.put(pathlib.Path(a).resolve()) for a in sys.argv[1:]]
src = (pathlib.Path(sys.argv[1]) / "tests/structure.py").read_text()
end = src.index("def unsettled_row_self_check")
def m(old, new):
    assert src[:end].count(old) == 1, (src[:end].count(old), old)
    return src.replace(old, new, 1)
report = "    if any(refused):\n"
once = "            if once_settled(key, landed):\n"
M = {
 "refusals not reported": m(report, "    if False:\n"),
 "once_settled off": m(once, "            if False:\n"),
 "both off (revert)": m(report, "    if False:\n").replace(once, "            if False:\n", 1),
 "ancestry off": m('if resolve_commit(main)[0] and _git_out("merge-base", "--is-ancestor", main, sha) is None:', "if False:"),
 "main-resolves guard off": m("if resolve_commit(main)[0] and _git_out(", "if _git_out("),
 "full-SHA test off": m("if sha is None or sha != recorded:", "if sha is None:"),
 "unsettle list off": m("sorted(rows - unsettled - settled)", "()"),
 "false-settle refusal off": m("            if rerecorded:\n                refused", "            if False:\n                refused"),
 "err dropped": m("refused = [err or recorded_at_moved(", "refused = [recorded_at_moved("),
 "no walk": m("            rows &= set(table or ())\n", "            pass\n"),
 "unreadable drops all": m("        if err is None:  # an unreadable", "        if True:  # an unreadable"),
 "settled walk not first-parent": m('"--first-parent", f"{recorded}..{base}"', 'f"{recorded}..{base}"'),
}
CODE = ("import sys;sys.path.insert(0,'tests');import structure;c=structure.unsettled_row_self_check();"
        "print(len(c),'checks, failed:',[n for n,o in c if not o])")
def run(kv):
    k, t = kv; R = cl.get(); p = R / "tests/structure.py"
    try:
        p.write_text(t)
        r = subprocess.run([sys.executable, "-c", CODE], cwd=R, capture_output=True, text=True)
        out = (r.stdout or r.stderr[-200:]).strip()
        return f"RESULT {k}: {'SURVIVED' if r.returncode == 0 and 'failed: []' in out else 'killed'} | {out}"
    finally:
        p.write_text(src); cl.put(R)
with ThreadPoolExecutor(cl.qsize()) as ex:
    for line in ex.map(run, M.items()): print(line, flush=True)
