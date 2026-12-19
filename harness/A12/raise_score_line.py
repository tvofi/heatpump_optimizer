#!/usr/bin/env python3
"""Harness (D5 C1, A12): budget_raise_gate.py's self-test comment says "one score line of the section must be
the figure score.py measures"; score_check() is executed on a body whose section holds the measured figure on a
NON-last score line. If the comment held, such a body would agree.
  python3 $OUT/harness/A12/raise_score_line.py --root .
Key: budget_raise_gate.score_check(body, measured)[0] on that body; and the comment text at the arm's header.
RESULT comment_says_any_line=<1 if the comment states 'one score line'> nonlast_true_figure_accepted=<0|1>
RESULT contradictions=<comment_says_any_line and not accepted>"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument('--root', default='.'); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ['tools/policy', 'tests']
import budget_raise_gate as g
src = open('tools/policy/budget_raise_gate.py').read()
says_any = 1 if re.search(r"#[^\n]*on the mandated arm, one score\s*\n\s*#\s*line of the section must be the figure", src) else 0
TRUE = "Architecture score: dS +0.0000 NULL"
body = (f"## Summary\n\nx\n\n{g.JUSTIFICATION_HEADING}\n\nPayments tried: moved a helper, shared a module.\n"
        f"{TRUE}\nArchitecture score: dS -0.0310 WORSENS\n\n## Tests\n\ny\n")
ok, why = g.score_check(body, TRUE)
print("score_check:", ok, why[:160])
ok_last, _ = g.score_check(body.replace(f"{TRUE}\nArchitecture score: dS -0.0310 WORSENS", f"Architecture score: dS -0.0310 WORSENS\n{TRUE}"), TRUE)
print("null control (true figure last) accepted:", ok_last)
print(f"RESULT comment_says_any_line={says_any} nonlast_true_figure_accepted={int(ok)}")
print(f"RESULT contradictions={int(says_any and not ok)}")
