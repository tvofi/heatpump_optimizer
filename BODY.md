R11-SEAM-learners part 1 (revision 3 of the approved design design/R11-SEAM-learners, approved at c47e10a137, verdict design-verdict/R11-SEAM-learners). Part 1 builds §3.3's priced terms (carry 4, #3767), §9 option C's closed-loop harness (carry 2, item c25b53cc) and §3.5's tracking-gate arms (carry 3, item 4a5e147b). #3835 merged §3.1, §3.2, §3.4 and §3.3's mechanical parts. This body describes only this diff against merge base fe561d0597.

Refs #3767. This body closes nothing.

What is built:
- D2-s3-10, `custom_components/heatpump_optimizer/sysid.py`: `_reading_noise_attenuation(rooms, error)` is the errors-in-variables attenuation of the fitted UA. Its reading variance is the larger of the fit's residual variance and a quantised sensor's `d**2 / 12`, divided by the room series' variance, and a flat room series (variance 0) reads infinite. `_slab_outcome` publishes it as `SysIdResult.ua_noise_halfwidth`. `slab_ua_adoption_halfwidth` adds it, at weight `READING_NOISE_WEIGHT` 1.0, to the quadrature sum of the profile, prior and told terms. The autocorrelation factor is not built (§3.3).
- D7-s2-02's unlearned intercept width is not built: a recorded refusal with §3.3's table. P5's told COP and outdoor widths are 0 and 0 and their members are not built, under the orchestrator's ruling that design revision 3 records (pending in `dev/programme/RULINGS.md`).
- `dev/audit/harnesses/sysid_told_keep.py` is restored and patches only symbols this tree has. It has a base arm, the intercept width at 0.10/0.12/0.15/0.3, and the noise term on and off. It is classified inert in `tests/closures.json`.
- `dev/audit/rounds/round11/D2/s3/m5_sysid.py` reads the gate's own interval, with the noise term where the tree has one.
- Carry 2, option C: `dev/audit/harnesses/cop_duty_floor.py` gains a closed-loop mode, in which each ask is a production plan's first step. No production change.
- Carry 3: `dev/audit/harnesses/cop_dither_fabric.py` gains `gate_off_*` arms. These show that the lost house cycles are `_interval_space_power`'s tracking gate (`COP_TRACKING_ERROR_GATE`). The residual goes to carry 2's stage (§3.5), which is the design's routing.
- `tests/guard_pins.py` `_sysid_noise_pins`: a 0.1 degC quantised night and a 0.02 degC white-noise night, each refused by the term and admitted at weight 0, and each missing its own interval there. A noise-free night is admitted. Two checks cover a flat room series: an infinite attenuation, which the gate refuses. A value check covers the `d^2/12` floor, and another the linear add.
- The structure ratchet: `class_excess_loc` 17074 -> 17053 and `module_excess_loc` 21809 -> 21808 were re-recorded downward at 72afb59f78. The noise term's lines were paid by deleting `_slab_outcome` comments that restated `SysIdResult`'s field comments (250e39867a).

## Head

`385b421132a8a9e329ea2003ef4f29cd92e667ef` is the head, on merge base fe561d0597 (origin/main). It adds one commit to 6fdae36e03, the head reviewed at review/4009 035faeace5 (blocked, mutation-vacuous). That commit changes only `tests/guard_pins.py`. It adds the white-noise night and the two flat-room checks, which kill the review's two survivors (`## Mutation proof`). No production or harness line changed: `git diff 6fdae36e03 385b421132 -- custom_components dev` is empty. So every figure the review took at 6fdae36e03 stands at this head.

## Mutation proof

Driver: `python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`, with the review's two survivors as the spec, on macOS:
- `read_var = max(float(np.var(error)), quantum_var)` -> `read_var = quantum_var` (`sysid.py:1193`). At 6fdae36e03 it reads `SURVIVED residual_half_dropped`. At this head it reads `KILLED residual_half_dropped`, on "a 0.02 degC white-noise night the term refuses misses its interval at weight 0". Unquantised readings make the `d^2/12` floor about 0, so only the residual half refuses that night.
- `if spread > 0.0 else float("inf")` -> `else 0.0` (`sysid.py:1195`). At 6fdae36e03 it reads `SURVIVED flat_room_zero`. At this head it reads `KILLED flat_room_zero`, on "a flat room series reads an infinite attenuation" and "a flat room series is refused by the gate's interval".
- The review killed these by its own driver at 6fdae36e03, and they stay killed: weight 2.0 and 0.5, `CLAMP_DROP` of the quantum floor, `quantum_var` 0, `steps>=0`, `spread>=0`, both `RETURN_DEL`s, the add deleted, the add moved into quadrature, the gate dropping its fourth argument, and the outcome publishing None. The six ledger pins of 6fdae36e03 (`tests/mutation_ledger/killed_by/sysid.py/_reading_noise_attenuation.*`, `@module.CONST.1b621853`, `slab_ua_adoption_halfwidth.RETURN_DEL.550f37f8`) are killed by `tests/guard_pins.py`.
- The finder's harness under the residual mutant (review evidence `m5_sysid_mut_residual.txt`) restores `white_0.02` 28 admitted with 6 misses and `white_0.05` 4 admitted with 4 misses. The new pin reproduces that on one white_0.02 night.
- The `d^2/12` floor: dropping it (`quantum_var = 0.0`) leaves `m5_sysid.py` at the head's 126/0/0/0 and keeps the quantised-night pin green. On this harness the residual term alone refuses the quantised arm, because a quantised reading's residual variance already reaches `d^2/12`. Design §6 said the floor's deletion must fail the quantised-night test. That does not hold here. The floor is killed only by the value check "a flat residual reads the quantum's d^2/12 over the room variance", which is the floor's own arithmetic, not a night it decides.

## Null control

- `mutant_run.py`'s NULL mutant, with no edit, reads `SURVIVED NULL` at both ends. `tests/guard_pins.py` is green unedited at 6fdae36e03 and at this head.
- The white night's null is the same night at `READING_NOISE_WEIGHT` 0. It is admitted, and its UA misses the interval the gate reads without the term (`abs(log(ua_fit / ua_true)) > hw`). So the refusal with the term on is the term's.
- The noise-free night of the same plant is admitted with the term on.
- `sysid_told_keep.py`: the head's `noise_off` arm equals the base tree's `base` arm night by night (review evidence `keep.sh`, `NULL-EQUAL`).

## Figures

Taken by the review at 6fdae36e03, macOS arm64; production is unchanged at this head.
- D2-s3-10, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_sysid.py` (head copy run at both ends): `white_0.005_admitted` 166 -> 126 (misses 1 -> 0), `white_0.02_admitted` 28 -> 0 (misses 6 -> 0), `white_0.05_admitted` 4 -> 0 (misses 4 -> 0), `quantised_0.1C_admitted` 11 -> 0 (misses 9 -> 0); noise-free 6 of 6 at both ends. Design §3.3 rev 3's table is reproduced exactly. `white_0.005` 166 -> 126 is the term's stated price. `--perturb-bar5` drops every noisy cell to 0.
- Liveness, `PYTHONPATH=tests/hastub:tests python3 dev/audit/harnesses/sysid_told_keep.py`: `keep_base` 7/8 at both ends, so the noise term costs no liveness night. The width rows read 7/7/6/3/0 at both ends (0.10, 0.12, 0.15, 0.3 kW), and this is D7-s2-02's refusal.
- D7-s2-02, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s2/m2_sysid_plant.py`: `biased_admitted` 3 stays open (the width is not built).
- `python3 tests/guard_pins.py` at this head: every `R11-SEAM-learners D2-s3-10` check passes, eight in all.

## Unpinned sites

none: the review's two survivors are killed above, and `tests / mutation`'s autofix pinned the rest at 6fdae36e03.

## Architecture score

`python3 tools/audit/archscore/score.py --diff fe561d0597b44675bf7d9fab30db66389ab2b11c` at 6fdae36e03 reads `Architecture score: dS +0.0000 NULL`. This head adds only test lines.

## Red checks

- `tests / nightly-status`: red at 6fdae36e03 (run 46843449295). It is not in `merge_train.py`'s owed-reds. It reads the scheduled nightly's state, not this diff. Cheaper detector: none, since no detector of this diff could predict main's nightly state.
- `tests / mutation` was red at fa850004ba. It was the predicted unpinned-site red (`tools/pr/ci_predict.py`, offline in `prepr.sh`) and `mutation-autofix` repaired it at 6fdae36e03. No countermeasure is owed.

## Forward-carry

- #3767, at this head: D2-s3-10 is built (the noise term) and the keep harness is restored. D7-s2-02's intercept width is refused, with §3.3's table (`biased_admitted` 3, `## Figures`). P5's told widths are 0 and 0 under the orchestrator's ruling that design revision 3 records, pending in `dev/programme/RULINGS.md`. So #3767 stays open, narrowed to "not priceable by a width on one night". Its roster entry's carry list holds the text (carry 4, handoff/audit-r11-roster). Carry: dismissed: no planned part prices these terms; §3.3 rev 3 records the refusal with its tables, and the issue stays open under R11-SEAM-learners
- #3769's residual: design §5's heated-flag arm, `m5_tankfall.py` `booked_kwh_unplanned_max` 3.0160 kWh. This diff does not touch it. It is held on R11-SEAM-learners' own roster carry list, carries 5, 17 and 18 at handoff/audit-r11-roster 08d5ba88fd (moved from the #3769 carry file by #3835, and from R11-OUTSIDE-HONEST-DHW-RUNS items 19430434 and 988e6b41). R11-SEAM-learners is the group that lists #3769. Design rev 2 §5 makes it this group's own-seam build, and rev 3 §7 plans no pull request for it. The group is carries-open, so `carry_audit.py` refuses a new carry to it. R11-OUTSIDE-SELF-SETTING-PUMP and R11-OUTSIDE-HONEST-DHW-RUNS are done. Which part builds it is the orchestrator's decision, which is pending. Carry: dismissed: already held as R11-SEAM-learners roster carries 5, 17 and 18, the live owner of #3769; the building part is pending the orchestrator
- The `d^2/12` floor is not behavioural on `m5_sysid.py` (`## Mutation proof`). Design §6's floor-deletion acceptance does not hold on this harness, and the floor is pinned by value only. Carry: dismissed: stated in this body as the review's note asked; the floor stays as design §3.3 rev 3 specifies it, a lower bound on a quantised sensor's reading variance

## Friction

none
