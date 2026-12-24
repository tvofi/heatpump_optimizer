"""Reviewer-built: the class of the block at 53fb9802 -- a commit argument of unsettled_caps() read from the wrong one of
base / line / upstream -- on every such argument mutants.py does not already swap. Judged by unsettled_row_self_check().
usage: swaps.py <clone> [<clone> ...]"""
import pathlib, sys
src0 = (pathlib.Path(__file__).parent / "mutants.py").read_text()
head, tail = src0.split("M = {", 1); body, run = tail.split("\n}\n", 1)
exec(head)
N = {"control": src,
 "table: line's rows for base's": m("base_table, err = budget_table_at(base)", "base_table, err = budget_table_at(line)"),
 "PR-local measured at line": m("revs, where = [base], f\"PR-local", "revs, where = [line], f\"PR-local"),
 "PR-local measured at upstream": m("revs, where = [base], f\"PR-local", "revs, where = [upstream], f\"PR-local"),
 "landing traced from base": m("landing_commit(key, upstream)", "landing_commit(key, base)"),
 "landing traced from line": m("landing_commit(key, upstream)", "landing_commit(key, line)"),
 "landed ancestor of line": m('"--is-ancestor", landed, base)', '"--is-ancestor", landed, line)'),
 "landed ancestor of upstream": m('"--is-ancestor", landed, base)', '"--is-ancestor", landed, upstream)'),
 "repair measured at line": m("cap, err = lowest(key, [base])", "cap, err = lowest(key, [line])"),
 "repair measured at upstream": m("cap, err = lowest(key, [base])", "cap, err = lowest(key, [upstream])"),
 "raise read against line's number": m("budgets[key] > base_table[key]", "budgets[key] > line_table[key]"),
 "branch settled on upstream": m("settled_rows(recorded, line)", "settled_rows(recorded, upstream)"),
 "main settled on upstream": m("settled_rows(main_recorded, line)", "settled_rows(main_recorded, upstream)"),
 "once settled on upstream": m("settled_rows(stamp, line)", "settled_rows(stamp, upstream)"),
 "once walk to upstream": m('f"{landed}..{line}"', 'f"{landed}..{upstream}"'),
}
M = N
exec(run)
