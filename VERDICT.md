Fix review: merge 4b3f64c950243078fb25e6fd2bf7e4ddfe32974d

bus-nonce: 14569dc7379d598f1f3c8bf20cd2782b

## Scope

Round 2, a delta review over the reviewed head e3bf280a42 (`Fix review: merge e3bf280a42`). The delta is one commit, 4b3f64c950, which merges origin/main b49ff198f5 by hand. `review_carry.py e3bf280a42 4b3f64c950` prints `FRESH-REVIEW`, because the merge is not automatic. I compared the merge's tree with `git merge-tree --write-tree e3bf280a42 b49ff198f5`. That merge conflicts in `tests/mutation_survivors.json` only, and the head's tree differs from it only in how that conflict hunk was resolved. Against main the head differs in `dev/programme/delivery/4156.md`, `tests/guard_pins.py`, the 33 sysid.py ledger rows and `tests/mutation_survivors.json`. No line under `custom_components/` changes, and main did not change sysid.py between 180f1b4eed and b49ff198f5. Nothing widens the review. The role contracts on main have not changed since the merge base.

## Evidence

- RESULT CI: `merge_train.py classify 4b3f64c950… --pr 4156` prints `GREEN 4b3f64c950243078fb25e6fd2bf7e4ddfe32974d pending: none red: none`, rc 0 (ev/classify.txt). The live head over REST (`pulls/4156` `.head.sha`) is 4b3f64c950, and `mergeable_state` is clean. The review packet refused `head-ready` because GraphQL is refused here, and classify read the head over REST instead. No red needs a `## Red checks` answer (ev/owed-reds.txt).
- RESULT mutation proof (step 1), re-driven at this head: ev/linedrive.py builds the 33 mutants of `mutation_table.inventory([sysid.py])` for the 26 anchors of the PR's added `killed_by/sysid.py/` rows. It mutates each one by line number in a `git archive` copy and runs `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`. Result: `NULL SURVIVED`, 30 KILLED, and 3 SURVIVED: f030484a `sigma2 >= 0.0`, 9174794d `excursion >= 1e-9` and 0eeb79b8 `/ ua >= 0.10`. Those 3 are the declared equivalent second mutants on shared anchors, and their sibling mutants are KILLED (ev/linedrive_pinned.txt). `mutant_run.py --spec` refused, because 72abb7dd's `old` text occurs twice in sysid.py (ev/mutant_run_pinned.txt), so I used the line-addressed driver. This is the same result as round 1. Main's merged-in additions to guard_pins.py do not change any kill, and no top-level name in guard_pins.py is defined twice.
- RESULT null control / kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 506 GUARD PIN CHECKS PASSED`, then `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels-guard_pins.txt).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- RESULT figures at merge base b49ff198f5 → head: sysid.py UNPINNED goes 41 → 0, and all modules go 841 → 800 (−41) (ev/figures-unpinned.txt). The −41 and the sysid.py 41 → 0 re-derive. The body's absolute counts do not (see Findings).
- RESULT steps 4–5: the three-dot diff touches no golden, no claim file, no `VERSION`, no manifest and no `RELEASE_NOTES.md`.
- RESULT step 6 / D12: the diff is test-only and sysid.py is byte-identical, so no D12 row is reachable. The body's matrix says every axis is unchanged, and that holds.
- RESULT step 13: `git merge-tree --write-tree origin/main 4b3f64c950` exits 0 (ev/merge-tree.txt).
- RESULT previous findings: the round-1 notes were paperwork, dismissed or carried. The Residual on 9174794d is still carried to R11-MUTATION-SURVIVOR-ROUTING, and the 9174794d second mutant still survives at this head, as declared.

## Findings

- Note: merge-resolution-misstated: the head merge kept main's side of the conflict hunk in `tests/mutation_survivors.json` and dropped only 1d68a67f. That brought back 6 sysid.py rows this branch had retired at e3bf280a42 (79ab3a2f, 8ea824b2, b175344d, 5bc864cc, f55b7c97, f262c256), and it kept main's new rows ebe7af8b and 3896349a. Those two anchors are also pinned by this PR's `killed_by` rows. The file now holds 8 sysid.py rows, and all 8 have a disposition in this PR. The body's "the 7 sysid.py rows this branch retires stay retired" and "7 → 0" are therefore false at this head. The record is inert for gating: `unpinned_sites` never reads it, and `drain_pool` draws only unpinned anchors. The next nightly's `record_survivors` drops every row whose anchor is no longer unpinned. Carry: dismissed: inert record, retired by the next nightly record_survivors; paperwork
- Note: figure-stale: the body's all-module UNPINNED "base 982 → head 941" and its survivor-row figures were measured at older bases. At merge base b49ff198f5 the counts are 841 → 800, and the −41 and sysid.py 41 → 0 are unchanged. Carry: dismissed: paperwork, the delta re-derives
- Residual: 9174794d's second mutant (`excursion >= 1e-9`) is still dispositioned equivalent by argument only, with no measured search (carried from round 1). Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

- `mutant_run.py --spec` refuses a spec built straight from `mutation_table.inventory` when a site's `old` line recurs in the file (72abb7dd). A reviewer has to hand-add context or use a line-addressed driver. Carry: dismissed: known, the body describes the same workaround
