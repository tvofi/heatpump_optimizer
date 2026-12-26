# ciproxy-deeplink-all-head2

VERDICT: PASS

Decision: whether the repaired driver at d678adf5 (#4935) kills the six dismiss plants.

Head: d678adf52766be84630b83d237a4728b8d0cb50c. Job ref: probe/job-deeplink-mutants-all 91734a95b6e8ea2793c83ff56759ca22881dfad8 (checked, unpacked outside the checkout).

Commands run (in order):
- clean card test, unmutated, inside dl_all.sh: rc 0, 2368 checks, `ALL CARD CHECKS PASSED` (not refused).
- plan_view.py on four worktrees: rc 0 each.
- r10_deeplink_mutants.py --self-test: 615 checks, 0 failed.
- `PLANTS="N2_replaceState_on_dismiss N5_open_on_dismiss K5_bare_open_on_dismiss K5b_bracket_open_on_dismiss K5c_open_call_on_dismiss K5r_bare_open_rendered_control" bash $P/dl_all.sh "$PWD" d678adf52766be84630b83d237a4728b8d0cb50c out-head2 0`: rc 0; workers 0-3 rc 0; `recorded 6`.

Result per plant (kills.jsonl, rc 1 = red on the plant, 2 to 3 failing checks each):
- N2_replaceState_on_dismiss: killed, 3 failing checks
- N5_open_on_dismiss: killed, 3 failing checks
- K5_bare_open_on_dismiss: killed, 2 failing checks
- K5b_bracket_open_on_dismiss: killed, 2 failing checks
- K5c_open_call_on_dismiss: killed, 2 failing checks
- K5r_bare_open_rendered_control: killed, 2 failing checks

No `NO KILL` lines: every plant was red with a failing check. The driver judges nothing; this is the measured record only.

Not run: none of the four-head or main runs in the job's README (out-main0/1, out-head0/1); this box ran only the six named plants, as its brief orders.
Inherited: none observed. Shallow-clone warnings were cleared by --unshallow before the run.
