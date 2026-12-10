Design review: approve 99d74ea20b7fe480683f53689659d981946d606f

Judged against 44bcd608243a2333aecde2f6be61460c67f2bc58. `git diff 84b68dc994 44bcd608` over the ten paths the note lists prints nothing, so the round-1 reading of the seams carries. Round 2 reviews `git diff 4f93c5fbf6..99d74ea20b`.

- Point 1 (class-open): closed. At base, beat_jobs.py:530 is the only live consumer of sweep_gantt's lines. `git grep -n "GANTT-" -- tools/ .github/ .claude/ tests/` outside the two producers returns beat_jobs.py:80, :497, :530, beat_jobs_selftest.py:660-667, :1426, instruments/{beat_jobs,gantt_drift,sweep_gantt}.py.md, INSTRUMENTS.md:74, :148 and sweep_template.md:78. The note's §5 covers each of these, and governance.yml:1611-1612 greps only the self-test summary line. The widened filter, the STALE arm beside :660-681, its null (the :667 digest compared as a string) and a MUTANTS entry beside `gantt_filter_dropped` (:1424) answer the fix asked for.
- Point 2 (harness): closed. replan.py:1123 initialises `demoted = set()`, and it is filled only inside `if evidence is not None` (:1124-1138). :1598 writes `liveness` as "stage word" without evidence. The self-test at :3265 asserts that a no-evidence `live` reproduces the stage-word plan. With the lede clause gated on `liveness == "evidence"`, the no-evidence page is byte-identical, so §6's null holds. The new arm that makes the clause unconditional is killed by that null.
- N1 corrected (beat_jobs.py:515 for-each-ref, :518-519 gh `number,title`). N2 recorded in §7.
- Sibling designs: across the open design/* refs, only R11-CARRY-TICK-OWED (sweep_gantt.recent_fired, C10) and R11-ARCH-OBJECTIVE (names plan_page.py as out of scope, design.md:137) mention these files. Neither claims the accept rule, page liveness or plan_beat's argv.
- Vacuous probe: not applicable, no code.

decision: orchestrator (still open from round 1, named per the contract): whether judging carry 4's fidelity to the 2026-11-13 prototype against carries 2 and 3 alone settles carry 4. That prototype script is out-of-tree session scratch. No fixer is dispatched before the orchestrator's ruling is quoted here.

Notes for the fixer:
- §3(B)'s byte-identical null assumes that every row build_rows labels by LIVE_STAGES at plan_page.py:282 has a plan entry whose `live` equals the stage-word test. replan computes `live` over `open_` only, after held and post-closure groups are removed (replan.py:1103, :1108). Assert the null on a fixture that includes a held group and a next-round group with a live stage word, not only on the plain case. Carry: R11-PLAN-PAGE-TWO-TAB (item N3)
- plan-beat's two new fetches must not reorder the existing `f.calls[0]` = replan assumption in beat_jobs_selftest.py:367 (`arg(f.calls[0], "--out")`). Index by the script name instead. Carry: R11-PLAN-PAGE-TWO-TAB (item N4)
