Fix review: blocked c9abe0422351510b88908cf83d506103f072b440 fix-incomplete: a holiday pair below min_temperature now saves, but get_temp_bounds still floors every holiday hour at min_temp, so the solve holds the house at the floor, not at the saved setback

bus-nonce: ea1d9b538d959de94c90150b80a052b2

## Block

- The PR states the rule "a holiday is a deliberate setback: the everyday minimum ... does not bound it from below" (`comfort_band.py:331-332`), and the validator now accepts such a pair. The runtime does not apply it. `OptimizationConfig.get_temp_bounds` (`optimizer.py:3086-3093`) ignores the holiday pair and returns `(min_temp, max_temp)` in the day window and `(min_temp - 0.5, max_temp)` outside it, on holiday dates too.
- Measured at the head (`ev/holiday_floor.txt`), with the owner's report's numbers (min 19.5, holiday day 19.5 / night 18): `comfort_band.violations` returns `[]`, while the holiday night hour gets `comfort_target=18.0 temp_bounds=(19.0, 23.0)`. That puts the target 1 °C below the floor.
- The undershoot penalty (`optimizer.py:3850-3856`: 10x quadratic plus the L1 floor term; the two-zone branch is the same) outweighs the deliberately weak pull-to-target (`_COMFORT_PULL_*`, normalised by `comfort_band = max(target - floor, 1.0)`). So the plan holds about 19.0 °C, not the 18 °C the user saved. The plan also sits in permanent target-below-floor deviation, which is the undiagnosable state the deleted `_band_errors` docstring says the band rule exists to prevent.
- At the base this pair could not be saved, so the solver never saw it. This head makes it reachable through options, `apply_schedule` and the slider (`services.py:1280-1284`, `coordinator.py:4325`), and the repair audit (`coordinator.py:7469`) now stays silent about it.
- Either repair is sound; picking one is the owner's product call, not this seat's:
  - (a) Honour the setback: on holiday dates, lower the floor that `get_temp_bounds` and `raised_floor` use. This needs `slot_drivers.py:55-63`'s holiday-drop attribution, the D12 rows (two-zone, mold floor, room lift) and a solve-level check that the planned holiday-night temperature reaches the saved pair.
  - (b) Keep the holiday pair floored, and ship part 2 (`_surface_section_errors`) alone, so the refusal the owner hit becomes visible.

## Findings

- Follow-up: `tests/entities.py`'s D12 matrix checks that `apply_schedule`, the slider and the repair audit accept the holiday setback. No row checks what the solve does with it, so all 8 rows pass while the setback is not delivered. Carry: dismissed: this is the block's own repair, owed by this PR's fixer before re-handoff
- Note: probe-drift: `vacuous_probe.py` rule C reports LINE-REVERT UNMEASURED at `config_flow.py:3013` and `:3696`. The body records these as `:3012` and `:3701` LINE_REVERT killed, and the lines moved in the later main merges. Restoring `_band_errors(...)` there raises NameError, because the head deletes `_band_errors`, so it is not a vacuous site. Carry: dismissed: line-number drift from main merges, not a survivor

## Evidence

- Head reviewed: c9abe0422351510b88908cf83d506103f072b440 (`ev/HEAD.txt`). The body's `## Head` names `1df2a20cac`. `17971e40a3` and `c9abe04223` are `ci: merge main` commits on top of it. `git merge-tree --write-tree origin/main c9abe0422351510b88908cf83d506103f072b440` gives rc 0, so it merges clean.
- Mutation proof re-run (`ev/mutants.txt`): the holiday-floor revert and two section-surfacing mutants each fail 4 of 1007 `config_flow_steps.py` checks, so both repairs are pinned. The check count is 1007 here and 959 in the body; the later main merges added checks.
- CI: `merge_train.py classify c9abe0422351510b88908cf83d506103f072b440 --pr 4339` printed `GREEN c9abe0422351510b88908cf83d506103f072b440 pending: none red: none` (`ev/classify.txt`). `review_packet.py` refused with `classify unreadable (rc 2)`, a GraphQL 403 from this sandbox. Cloud CI ref `ciproxy/4339-c9abe042` RESULT.md reads `VERDICT: PASS` at this head. The owed-reds set is `ev/owed_reds.txt`; the body's red checks are not in it.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff.
- Figures I did not re-derive: `module_excess_loc` 21593 -> 21592 in the budget file (the body quotes 21600 -> 21599 at an earlier base), the archscore dS +0.0000, and the entities and features check counts. CI's PASS covers structure.
- Round: first review of this PR.
- seat_comms ran its init and heartbeat loop. The topic used is the seat text's `reviewer-rev-4339-ea1d9b53`; PROMPT.md names `rev-4339`.
