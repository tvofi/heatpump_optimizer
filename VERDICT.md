Fix review: merge c443a1bc9e56200eb0272f671a678c5931f6551e

bus-nonce: c32566161783548675e72843466b5c2a

## Scope

Round 1, full review (no earlier verdict). PR #3965 is a root-cause record: `dev/audit/rca/r11-carries-open.md`, its scripts and outputs under `dev/audit/rca/r11-carries-open/`, one `_rca` entry and one `rca` citation in `dev/audit/config/bugclasses.json`, and `dev/programme/delivery/3965.md`. It touches no file under `custom_components/`, no test, no tool, no policy file, no `*_budgets.json`, no claim file, and not `VERSION`, the manifest or `RELEASE_NOTES.md` (three-dot name list at the head).

## Findings

- Note: carry-missing: the body's `## Forward-carry` is `n/a` and P1, P2 and P3 are "kept in the record" for the round-end instrument triage, with no destination file or proposal id. `git grep -i "instrument-carries-to-round-end"` at origin/main `1d9255838f` finds nothing, so the record's "(`instrument-carries-to-round-end-triage`, tooling freeze)" names no tree object. The precedent `dev/audit/rca/r11-tests-red-at-review.md:184` names a proposal id (`P-R11-DISPATCH-UNIT-REDS`) for the same stage. As it stands, the triage seat finds P1 to P3 only by reading this RCA file. This is paperwork under C5 and does not block. Carry: dismissed: the proposals are in the tree at dev/audit/rca/r11-carries-open.md section 8, which the round-end triage reads; the orchestrator assigns them proposal ids at intake
- Note: figure: section 2a says build_cases finds "22 transitions to `carries-open` with a pending carry", but `timeline.out` and section 5 count 23 merges that entered with pending carries (sum 100, which section 7's cost(defect) uses). The missing case is R11-WHATIF-PAIR-SCATTER (ENTER at `6bf280636f`, pending=1). `build_cases.py` drops it: its resume row fails the `isinstance(pr, int) and commit` filter, and the record does not say so. Neither the "0 of N on main / N of N on the overlay" conclusion nor the cost test depends on that one case. Carry: dismissed: a one-case disclosure gap in a figure that changes no conclusion of the record

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main c443a1bc9e` printed tree `04637648a07a` and exited 0. No conflict.
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` was empty, so the contract read is current.
- RESULT CI: `merge_train.py classify c443a1bc9e56200eb0272f671a678c5931f6551e --pr 3965` printed `GREEN c443a1bc9e56200eb0272f671a678c5931f6551e pending: none red: none` and exited 0 (`ev/classify.txt`). The packet's only red, `tests / nightly-status`, is not in `merge_train.py owed-reds`, so it owes no `## Red checks` answer. The body answers it anyway. The body also answers the earlier-head reds on `governance / wave-script` and `instrument-self-tests` (at `2a509d25d2` and `ba4b9a0cda`), each with a named cheaper detector (`prepr.sh` running `fold_ledger.py check` and `agreement.mjs`).
- RESULT mutation proof (step 1): no production line exists to delete, so no mutant is owed. The measured change is the local P1 overlay. I rebuilt it from main's `postmerge.py` with the PR's `make_overlay.py`, and it is byte-identical to the committed `overlay/postmerge.py`. Main's `postmerge.py` at `1d9255838f` is identical to the `b34a7a2386` copy the record measured.
- RESULT replay of #3945, my own case (`ev/replay_3945_rerun.txt`). Inputs: the roster at `5962d1cb6a^` and the merged #3945 body as read from GitHub. I kept the per-carry lines verbatim in form and abbreviated the prose (the reviewer's copy, disclosed). Results:
  - main: `nothing owed` (rc 0). The overlay owes carries 0 to 4 (rc 1).
  - My control body (DISPOSED lines for carries 0 to 3): main queues 4 marks and owes nothing. The overlay queues 4 marks and owes only `carry[4]`. This reproduces the record's control.
  - Mutant m1 (overlay block disabled, `if g_ is not None` changed to `if False`): owes 0 on both, which is main's behaviour. So the movement comes from the inserted block, not from the replay.
  - Mutant m2 (the keyed-carry filter changed to `if True`): the control owes all five carries. So the control would catch an overlay that went green by skipping.
- RESULT committed TALLY lines: `replay_main_mod_defect` 0/22 owed, `replay_overlay_defect` 22/22, `replay_main_mod_null` and `replay_overlay_null` 0/12, `replay_overlay_control` 1/1 owed, with only carry[4] in it. I did not re-run all 22 defect and 12 null cases, because their bodies were fetched into the fixer's scratch (`<scratch>` paths in `cases_*.tsv`). I re-derived one defect case and one control (above).
- RESULT figures re-derived at the head against roster `2a229c4189`:
  - `census.py`: output identical to `census.out`.
  - `timeline.py`: identical to `timeline.out`.
  - `dwell.py`: identical to `dwell.out` (23 entered with carries, 16 closed, median 24.9 h; marks moved 46, implemented 40, dismissed 12; 35 pending at the tip).
  - `round_name_proto.py`: identical (`TALLY append-group ops=25 refused=1`, owner-cited control passes).
  - `r12_life.sh`: not-started at `d31aebd826` 17:16:18, absorbed at `29040db038` 00:02:45, which is 6.8 h.
  - Each re-run's output is under `ev/`.
- RESULT grammar claims at `b34a7a2386`:
  - `git grep "built here"` over `.github dev/governance tools/pr tools/policy .claude/skills tools/audit/briefs` and the instruments guide: no hit. The only hit is `bus.sh:2508` (P605), as stated.
  - `git grep carries-open -- dev/governance`: no hit.
  - At origin/main: `SEATLESS_STAGES = UNBLOCKABLE_STAGES + ("carries-open",)` is at `orchestrator_tick.py:230`, and `CARRY_DEST_CLOSED = CARRY_CLOSED + ("carries-open", "refuted")` is at `roster_lib.py:687`. That is the two-reader contradiction section 2b states.
  - `DISPOSED` at `postmerge.py:68` matches the quoted pattern. The merged #3945 body's `- **Carry 0 (b30f48ba), ...` lines do not match it.
- Not re-derived: "2 of 66 merged bodies with carries hold a DISPOSED line" (`disposed_census.txt`). Re-deriving it needs all 66 bodies from GitHub. I confirmed only #3945's absence. `run_proto.sh`'s "6 unique owners, 3 wrong" needs the fixer's scratch `groups_prs.txt` and bodies, so I did not re-run it either. The cost-test arithmetic holds: 100/23 = 4.35 carries per merge, x 4.66 min, + 1 set-stage op = about 25 min. The 4.66 min per-op cadence was not re-derived, and no script in the tree prints it.
- RESULT steps 2, 3 and 6: the finder's harness is the record's own replay and census, committed in the tree. I re-ran both ends: main as the defect end, the overlay plus the null and control cases as the fixed end. Class opening: section 5 enumerates the class's reach (the `Carry: <GROUP>` grammar, the `UNDISPATCHED` reading, later-round names in the R10 and R11 rosters). No seam returned outside the record.
- RESULT steps 4 and 5: no golden or claim file is in the diff. `VERSION`, the manifest and the notes heading are untouched.
- RESULT step 14: the only moved metric-like object is `bugclasses.json`, which gains a `status: proposed` `_rca` entry and one `rca` citation. Both are earned by the record they index, and `fold_ledger.py check` is green in CI (`governance / wave-script` success at this head).
- RESULT step 16: n/a, no actuator path.
