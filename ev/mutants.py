"""Reviewer-built: mutants of the rule lines 1f907121..53fb9802 adds or changes, judged by unsettled_row_self_check().
usage: mutants.py <clone> [<clone> ...]   (disposable clones at the head; one mutant at a time in each)"""
import pathlib, queue, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cl = queue.Queue(); [cl.put(pathlib.Path(a).resolve()) for a in sys.argv[1:]]
src = (pathlib.Path(sys.argv[1]) / "tests/structure.py").read_text()
end = src.index("def unsettled_row_self_check")
def m(old, new, s=None):
    s = s or src
    assert s[:end].count(old) == 1, (s[:end].count(old), old)
    return s.replace(old, new, 1)
M = {
 "control": src,
 "REVERT settle by the commit's own table": m("held = main_line_commit(sha, base)", "held = sha"),
 "REVERT line is the merge base": m("line = main_line_commit(base, upstream)", "line = base"),
 "both reverts": m("held = main_line_commit(sha, base)", "held = sha", m("line = main_line_commit(base, upstream)", "line = base")),
 "line not first-parent": m('"--first-parent", tip, f"^{rev}"', 'tip, f"^{rev}"'),
 "line newest missing": m('f"{since[-1]}^1"', 'f"{since[0]}^1"'),
 "line no ^1": m('f"{since[-1]}^1"', 'since[-1]'),
 "table/walk: absent from line's": m("absent = rows - set(base_table)", "absent = rows - set(line_table)"),
 "main_recorded from base": m('line_table.get("recorded_at", "")', 'base_table.get("recorded_at", "")'),
 "branch settled on base": m("settled_rows(recorded, line)", "settled_rows(recorded, base)"),
 "main settled on base": m("settled_rows(main_recorded, line)", "settled_rows(main_recorded, base)"),
 "fallback base table": m("set(line_table) if main_settled is None", "set(base_table) if main_settled is None"),
 "once walk to base": m('f"{landed}..{line}"', 'f"{landed}..{base}"'),
 "once settled on base": m("settled_rows(stamp, line)", "settled_rows(stamp, base)"),
 "line_err dropped": m("if err or line_err:", "if err:"),
 "no-table by base": m("if line_table is None:\n        return found  # main", "if base_table is None:\n        return found  # main"),
 "walk on side commits": m('"--first-parent", f"{held}..{base}"', 'f"{held}..{base}"'),
}
CODE = ("import sys;sys.path.insert(0,'tests');import structure;c=structure.unsettled_row_self_check();"
        "print(len(c),'checks, failed:',[n for n,o in c if not o])")
def run(kv):
    k, t = kv; R = cl.get(); p = R / "tests/structure.py"
    try:
        p.write_text(t)
        r = subprocess.run([sys.executable, "-c", CODE], cwd=R, capture_output=True, text=True)
        out = (r.stdout or r.stderr[-200:]).strip()
        return f"RESULT {k}: {'PASSES' if r.returncode == 0 and 'failed: []' in out else 'killed'} | {out}"
    finally:
        p.write_text(src); cl.put(R)
with ThreadPoolExecutor(cl.qsize()) as ex:
    for line in ex.map(run, M.items()): print(line, flush=True)
