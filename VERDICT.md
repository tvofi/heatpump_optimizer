Fix review: merge 52c15465fa72506ef22e9c32b6e494aa12bb434b

bus-nonce: 81171393db8ea264aec2d16208d9d881

Round: first (no prior reviewed head). Measured at 52c15465fa72506ef22e9c32b6e494aa12bb434b; base (merge base with origin/main) da9dee363da26fbce2711517275e13be426ffbda.

## Evidence

- RESULT classify=GREEN: `merge_train.py classify 52c15465fa72506ef22e9c32b6e494aa12bb434b --pr 3970` printed `GREEN 52c15465fa72506ef22e9c32b6e494aa12bb434b pending: none red: none` (ev/classify.out). `tests / nightly-status` is red but is not a required context and is not in the `owed-reds` set, so it owes no answer.
- RESULT merge_tree=clean: `git merge-tree --write-tree origin/main 52c15465fa72506ef22e9c32b6e494aa12bb434b` exits 0 (origin/main da9dee363d, which is this PR's base).
- RESULT roles_current=yes: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- RESULT mutation_proof=8/8 killed: I re-ran M1 to M8 as the body names them, plus a null run (M0) that passes both blocks: `ALL 13 FEATURES BLOCK PASSED` for STEP-KICK and `ALL 1` for T11. Every named mutant fails its block: M1, M2, M3, M5, M7 and M8 each give `1 of 13 FEATURES BLOCK FAILED`, M4 gives `1 of 1` on T11, and M6 gives `KeyError: 'swap_passes'`. The driver and its output are in ev/mut_driver.py and ev/mutants.txt. I emitted the preludes on this seat with `features_block.py --emit-prelude`.
- RESULT reviewer_mutants=7 tried, 4 killed: M9 (swap_at from rec.at), M10 (space_inlet_c dropped), M11 (level_kw from drawn_kw) and M12 (tailed never set) are killed. M13, M14 and M15 survive; see Findings.
- RESULT harness_self_test=30/30: the synthetic self-test (seed 3881) at the head prints every EXPECTED RESULT in the header. The 11 new `log_` lines match, including `log_perturb_anchor_delta=5` and `log_perturb_write_fidelity_delta=-5`. At the base da9dee363d the 19 series-arm lines are byte-identical (ev/harness_base_da9dee363d.txt against ev/harness_head.txt), so the claim that the series arm is unchanged holds on the synthetic install. The finder's harness is this group's own committed harness, dev/audit/harnesses/r11_owner_step_kick.py. I could not re-derive the owner's-bundle figures (replayable 17 to 4, fidelity_hits 13 to 0): bundle 14 is private and not on this seat.
- RESULT structure=PASSED, features_freeze=HOLDS (0 refusals), archscore=`dS +0.0000 NULL`, all at the head. tests/features.py is 105814 lines at the head and at origin/main da9dee363d, so the diff is flat. The body's 105810 was read before main's last merge.
- RESULT env_drift=`NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`. The diff touches no claim file, no golden, no VERSION, no manifest and no RELEASE_NOTES.md (three-dot diff empty on those paths).
- RESULT class=one seam: `ArbiterState.last_pass` has one writer, `_note_pass` (pump_arbiter.py:1341), and its one caller is at pump_arbiter.py:1917. So every Control pass reaches `SwapLog.take` through the same `_settle` gate as the write. No other entry needs disposition.
- RESULT budget: `module_excess_loc` 21590 to 21589 is a decrease that the reflowed docstrings in pump_arbiter.py pay for; no budget is raised.
- Note: figure-stale: the body's structure line quotes 21598 to 21597 and features.py at 105810. These were taken before main's merges; the tree records 21590 to 21589 and 105814, and the body's Head section names 21589. This is paperwork and does not block.
- Note: harness-circular-self-test: in the synthetic install, `_synthetic_log` sets each logged `written_c` from `_log_pair` itself, so `log_fidelity_hits=88` is true by construction there. The `log_perturb_write_fidelity_delta=-5` perturbation does show the comparator moves. Fidelity against production is only measured on a real bundle, which is leg S's bundle. The features check `STEP-KICK swap log` separately pins the logged first write equal to the write sent end to end.

## Findings

- Follow-up: three row fields that leg R reads are not pinned by any suite check. Setting `band_low_kw`, `gate_c` or `origin` to None in `SwapLog.take`'s row passes both blocks (M13, M14, M15 in ev/mutants.txt). The harness's `_mappable` drops a row with no gate or a foreign origin, so leg R would go void (`log_replayable=0`, `log_leg_r_pass=False`) and not pass falsely, and a None band raises in `flow_setpoint_for_level`. The loss would therefore show on the owner's first post-deploy bundle, but not in CI. Carry: dismissed: a diagnostics-only row whose loss turns leg R visibly void or raising on the owner's bundle, not a silent pass; no production write reads it
