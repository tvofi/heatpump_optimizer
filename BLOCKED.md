Question: the red does not reproduce, at the head or from this diff; which branch of the brief applies? Hand off cd77caf83c4dde8183bccb5025b5b2274abd7064 unchanged, or re-run the CI stand-in?

Seat fixer-r11-closeout-cleanup-state, PR #4777, head cd77caf83c4dde8183bccb5025b5b2274abd7064, origin/main d178aa90ce4ad9a666273a0e4bc2c5c486c63201 (the head descends from it, so the merge base is main's tip), 2026-12-20T11:15:46Z.

The brief covers two cases: the diff causes the red (fix it), or main also fails (report and stop). The measurements below fit neither.

1. The diff: dev/programme/delivery/4777.md, dev/programme/round11/state/{FLOW-BOARD,NEXT-SESSION-PROMPT,PLAN-TABLE,RESUME-CURRENT}.md, and tests/layout.json, which adds dev/programme/round11/** and dev/programme/round11/ (`git diff d178aa90...cd77caf8 --stat`). Nothing changes .github/PULL_REQUEST_TEMPLATE.md or tools/policy/policy_lint.mjs.
2. The acceptance the check drives, `node tools/policy/policy_lint.mjs` (the path layout.locate gives for .claude/workflows/policy_lint.mjs): rc=0 at the head and rc=0 at origin/main, and the two outputs are byte-identical (diff printed nothing).
3. The check's own fixture, `_template_arm_fixture` exec'd from tests/entities.py, PYTHONPATH=tests/hastub: returns (1, 0) at the head and (1, 0) at origin/main. That is the pass shape, and its null control holds: the template without `## Forward-carry` still gives rc=1.
4. A full `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head, under a 600 s timeout: 3336 "ok the template arm turns the acceptance red on a template that fails its own contract (and the real template keeps it green)". The timeout killed the run at line 3499, before the summary. Every FAIL-prefixed line before that point is an indented sub-result of a fault-injection self-test (a3:/a4:/hb: ...), not a top-level check.
5. ciproxy/4777-cd77caf8 RESULT.md reports the same tree as policy_lint rc=0 standalone, while the run inside entities.py read the real template as rc=1. Its own note says heavy self-tests ran concurrently with the scoped gate on the same box, and entities.py took 1232 s there. Inference, not measured: concurrent work disturbed policy_lint's inputs, so the red belongs to that environment and not to this diff.

No code change was made, because no defect could be reproduced to fix.
