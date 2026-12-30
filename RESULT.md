CONFIRMED 7 of 19

# bug-cause-confirm: round 12 causes, second reader

WRONG 11, UNDECIDED 1. Trees: origin/main dfbf802919 with 752107c378 merged; roster 073e388475; proposals 91fb99399d.
Blame was run by hand at each repair's parent; the fill's script (ev/per.py) was not re-run.

## File and trial

`set-bugs-confirmed.json` holds the 7 CONFIRMED rows from the template, confirmed_by reviewer:probe/pre-t-bug-cause-confirm@9722ce1b9852ba8fab262d4cbdec66a55bd04224. Against the filled causes, 6 change the cause and 1 (D14-k2-E5) keeps it.

Trial on a copy, without --push:

    python3 -I tools/audit/seat/roster_edit.py set-bugs ALL @set-bugs-confirmed.json --checkout . --worktree <fresh dir> --roster-ref handoff/audit-r12-roster --branch handoff/audit-r12-roster --lint-cwd <clean origin/main tree>

rc 0, lint gate 0 errors. `loop_ledger.py --require-recorded --round 12 --dir <roster dir> --register dev/audit/rounds/round12/plan/REGISTER-r12.json`: before rc 0, 0 refusals; after rc 0, 0 refusals. Without --register both exit 2 (no register found beside --dir). Both runs need the records branch's rca file in the tree, as the fill reported.

## Notes on the method

- The 11 WRONG rows keep what is filled; the "right one" column is what this read found and is not in the set-bugs file.
- D13-k3-1, -4, -5: the fill's script drops dev/ paths, so it blamed d11lib.py and never dora_keys.py, where these faults are. Carry: R12-OWNER-BUG-CAUSE
- D14-k2-D3 and D17-k3-6: the proposed cause is the finding's own issue number, taken from a commit subject. Carry: R12-OWNER-BUG-CAUSE

## Rows

C = custom_components/heatpump_optimizer. "repair" is the commit read; "line" is at the repair's parent; "brought by" is the pull request whose first-parent merge brought the blamed commit to main.

| finding | proposed | verdict | right one | repair | file:line at repair^ | blamed commit (brought by) | why |
|---|---|---|---|---|---|---|---|
| D0-s3-04 | #3704 | CONFIRMED | | 0eccfb377e | tools/audit/regret_oracle.py:214-215 | 68f9458274 (#3704) | the score's two-zone minimum was first written there; no earlier copy |
| D14-k1-7 | #3571 | CONFIRMED | | ff160170c8 | tools/audit/text_ledger.py:205-210 | e130ee97a4 (#3571) | the scanner was created there with both uncounted newlines |
| D14-k1-9 | #3359 | WRONG | #2069 | e3ff25d5c3; 0d338df4d8 | tools/audit/seat/merge_train.py:4153; tools/pr/app_push.sh:183-211 | fcdfb82b6b (#3359); 6b1d0c4663 (#2069) | #3359 wrote the stop message only; the publish of an ungraded merged tree is the recarry skip path of #2069, which 0d338df4d8 (names four ids) repairs |
| D14-k2-D3 | #4575 | WRONG | #1847 | aef84e06b5 (c2534f72f0) | tools/policy/agreement.mjs:622,629-631 | 282731eaed (#1847) | #4575 is the finding's own issue; discovery's two patterns date from #1847. c2534f72f0 only replaces lines aef84e06b5 added |
| D14-k2-E1 | #2585 | WRONG | not one PR from git (reader: #2029) | fcb7c29632 | .github/workflows/nightly.yml:1093-1096; tools/audit/seat/record_row.py:804-812,864 | abf4f40b7b (#2585); ce8c7624d7 (#2029) | #2585 moved the hold call from tests.yml (line 4008 at abf4f40b7b^, first written by ce8c7624d7). The reader is #2029's; a deferred gate red arrived later (merge_train gate_busy 9be54d320f, #3290; ci fa921fd591, #3230) |
| D14-k2-E5 | #2622 | CONFIRMED | | 3c7c57a86d | tools/audit/seat/ci_probe.py:229 | 730ac0c141 (#2622) | cancel was written there with no read of the run |
| D13-s2-01 | #3846 | CONFIRMED | | 35456b78f3 | tools/audit/seat/merge_train.py:1299-1331 | f20b2af5d1 (#3846) | #3846 removed the merge-base comparison, so a step red on main counts when the diff's scope reaches it |
| D13-k3-1 | #900 | WRONG | #2673 | 187c27de5d | dev/audit/rounds/round4/D11/dora_keys.py:211,240,273-274 | c68259b87f (#900); 85d13b8598 (#2673) | the proposal blamed d11lib.py (paging), not this fault. Keying by run name is #900's; #2673 put the sha into ci.yml's run-name, which made every CI run its own key |
| D13-k3-4 | #900 | WRONG | #1433 | 187c27de5d | dev/audit/rounds/round4/D11/dora_keys.py:354-356 | 5b367a63bd (#1433) | merge-keyed failures over every check run were written there; the cancelled-run half grew with main-cancel.yml (290ea4687c) |
| D13-k3-5 | #900 | WRONG | #1433 | 187c27de5d | dev/audit/rounds/round4/D11/dora_keys.py:357-360 | 5b367a63bd (#1433) | head-keyed failures were written there |
| D13-s1-01 | #2645 | CONFIRMED | | dd533ed7a6 | tools/audit/seat/flow_metrics.py:101,131 | 90241fc368 (#2645) | pr_patch against the tree's merge base was written there |
| D4-k2-A2 | #2912 | WRONG | #1140 | 84c8ab697a | C/config_flow.py:3688-3695 | 8bdab62ce6 (#2912); be9e323d77 (#1140) | the Hz minimum and maximum fields entered the flow with #1140 with no ordered check; #2912 restructured the errors function |
| D17-k3-6 | #4456 | WRONG | #11 | 6acc8043fc, 16f07dcdd5 | C/coordinator.py (SystemIdentification built at setup, never restored) | 5f6ada5e25 (#11) | #4456 is the finding's own issue; the armed state was memory-only from its first wiring |
| D7-k3-13 | #2819 | WRONG | #4001 | 4465289003 | C/wood_fuel.py:285-288; C/hybrid_source.py (_step_label, _pump_heat_costs, cheaper_steps) | 54df763c89 (#2819); 4062882e28 (#4001) | #2819's lines read a missing price as free heat; the two comparisons in one payload, one rounded and one not, both arrived with #4001 |
| D17-k3-2 | #340 | WRONG | #735 | ff59148127 | C/services.py:1157-1175 | ca937daae5 (#340); 8dc7813cf9 (#735) | #340's check was right before the call had toggles; #735 added dhw/wood after it |
| D12-s3-04 | #4276 | UNDECIDED | | c8b70a7a42 | C/dhw_charges.py:157 | 4665cc445b (#4276) | #4276 removed the floor raise for clamped installs (run = max(0.1, p_max*0.8, floor if clamped)); for the others the run was 0.8 of nameplate before it (planner at cdad22619d, #3805). git does not say which case the finding's 2 of 4 are |
| D16-k2-9 | #3869 | CONFIRMED | | 63a47e5f97 | C/duty_switch.py:734,761-766 | b72e97c8a7, 5b7ae2ff89 (#3869) | the minutes measured from now were written there |
| D2-s2-05 | #1858 | WRONG | #3006 | 20cf4ce4a6 | C/dhw_planner.py:1425-1480 | 257f503706 (#1858); e2b582d25c (#3006) | #1858 moved the planner core; the row was right until e2b582d25c made the LP's energy bound derated heat (cop * heat_per_cop_kw) and left the headroom row dividing it by cop |
| D9-s1-02 | #3805 | CONFIRMED | | cffc99a675 | C/dhw_charges.py:169-170 | b638f1ce96 (#3805; first written cdad22619d, #3805) | the per-solve COP column and commit stage are that PR's own |
