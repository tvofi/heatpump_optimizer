Fix review: blocked 9ab696b61328496cbb209f7e0d8e518fb92ad02f tests-red: features freeze refuses tests/features.py 106243 lines over the merged manifest's 106242 (tests / fast (3.14, 1/4))

bus-nonce: 97dcba82f568ef21d3faa3e113f21218

Round 2 (delta review over afbf95c9df0747a048cabc725d68617ca5fec6d9, whose verdict a0466dec blocked on `class-open: axis d12 unenumerated (e.g. replayed interval on two zones on)`).

## Scope

The packet's `## Review scope` reads `delta`. The PR's own diff changed in two files only, compared three-dot at each head: `tests/features_model.py` (commit b0cb797f, tests only) and `tests/structure_budgets.json`. The rest of `git diff afbf95c9df 9ab696b613` is main's merges (#4183, #4261), resolved as plain merges. The delta has no production (`custom_components/`) change, so the review does not widen.

## Block

The head's main merge leaves a required test red. `tests / fast (3.14, 1/4)` (job 151086588836) fails `tests/entities.py` with `4 of 3084 ENTITY CHECKS FAILED`. The failures are the features freeze and its three null controls, which read the same refusal: `lines: tests/features.py has 106243 lines, above the 106242 tests/features_frozen_budgets.json records` (`ev/ci_fast1_failures.txt`). `tests / fast (3.14)` is in the `merge_train.py owed-reds` set.

Reproduced at the head: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: REFUSED (1 refusal(s))` (`ev/features_freeze_head.txt`).

Cause, from the line counts at each commit:
- At `afbf95c9df` and at `b0cb797fe3`, `tests/features.py` and the manifest were both 106244, so the check passed.
- Main's 5557bb4c2e (#4183) re-recorded the manifest down to 106242, the line count of main's own tree.
- The merge took main's 106242. This PR's `tests/features.py` lines leave the merged file at 106243.

The check names three ways to clear it: net the growth out, move the test to a seam script, or raise `lines` through `budget-raise-gate`. The fixer picks one. A raise needs the same mandate or approval route as the other raises.

The r1 block itself (d12 zone and meter rows) is resolved; see below. A re-review after the repair is a delta review over this head.

## Block resolved (r1, a0466dec)

- The zone axis is enumerated and tested. Check "the replayed interval on each zone layout (one / two on / auto)" drives `_observe_hybrid_interval` and both freeze rows for four layouts: one zone, two zones on, auto without a zone key and auto with one. Each layout runs at three tank cells placed by its own kernel's curve. The null control is asserted inside the check: auto without a zone key equals the one-zone figures exactly. The check also pins the r1 probe's 28 C divergence as intended behaviour: source heat on one zone, `(0.0, 0.0)` on two.
- The heat-meter row is enumerated and tested on one zone and two, behind a 750 L tank and a 10 L tank. The meter absent (`None`) is the null row. The check asserts that the step receives exactly what the meter reads.
- The house-flow-meter row is enumerated and tested on one zone and two. The meter absent is the null row and must equal the zone check's unmetered figure. The metered rows must satisfy the energy identity (source less store charge = metered kW × 0.25 h).
- The body's D12 matrix carries all three rows (BODY lines 137-139).

## Evidence

- Head measured: `9ab696b61328496cbb209f7e0d8e518fb92ad02f` (`ev/HEAD.txt`), the live head by REST `pulls/4273`. Merge base `3a96a0182a`. `git merge-tree --write-tree origin/main <head>` exits 0, so the head merges cleanly (`ev/merge_tree.txt`).
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty. In the three-dot diff, `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched.
- At the head, `PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 194 FEATURE CHECKS (MODEL SEAM) PASSED` (191 at r1, plus the three new checks; `ev/features_model_head.txt`). `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- Reviewer's targeted mutants (driver `ev/mutant_driver.sh`; results `ev/r_*.txt`, log tails `ev/mut_*.log`). Each ran in a fresh worktree at the head against `tests/features_model.py`, and all 5 were KILLED. Each failed the new check for the reason that check states:
  - `heat_none`: `_observe_hybrid_interval` passes `None` instead of `_interval_measured_heat_kw(coord)`. Only the heat-meter check fails.
  - `house_none`: it passes `None` instead of `coord._flow_bias.house_heat_kw`. Only the house-meter check fails.
  - `meters_swapped`: the two meter arguments are swapped. The heat-meter and house-meter checks fail.
  - `replay_house_drop`: `_replay_step` passes `house_heat_kw=None`. The house-meter check fails, plus the existing check "the interval replay hands the house meter's kW to the step as given".
  - `two_zone_off`: in `thermal_model.py`, `simulate_step`'s `if self.params.two_zone_enabled:` is replaced by `False`. 14 checks fail, the new zone and house checks among them.
  - The first two mutants survived every check at r1 and are killed only by the new checks, so the repair is not vacuous.
- `vacuous_probe.py` (proto/vacuous-probe) at the head: `VACUOUS-PROBE: PASS -- 5 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- The raise is unchanged from r1, against main's newer base. Three-dot at the head: `class_excess_loc` 16777 -> 16787 (+10) and `module_excess_loc` 21546 -> 21602 (+56). At r1 it was 16804 -> 16814 and 21524 -> 21580. `score.py --diff 3a96a0182a HEAD`: `Architecture score: dS -0.0052 WORSENS (inadmissible: coord_footprint 2488->2497)`, the same as r1 and the body (`ev/archscore.txt`). The delta adds no production line, so r1's reading of payments (1) to (7) stands.
- Carry: the one routed carry, R11-OUTSIDE-HYBRID-SOURCE-P3C (item 9cdf6c3d, r1's residual), reads as resolved on `origin/handoff/audit-r11-roster` (packet `carry_audit`: 7 routed, 0 unrouted).
- Figures not re-derived by the reviewer: the curve values 31.22 C (one zone) and 27.65 C (two zones) in the body and commit message. The zone check asserts only that the two-zone curve is below 28 C and the one-zone curve above it, and it passes.
- CI: `merge_train.py classify 9ab696b613 --pr 4273` read `WAIT 9ab696b61328496cbb209f7e0d8e518fb92ad02f pending: gate red: none` (rc 3) on every poll from 13:39 to 14:16 UTC (`ev/classify_poll.txt`). `tests / mutation` and `tests / coverage` were still running, so classify had not yet judged the reds below. The live check-runs at the head are in `ev/head_checks.txt`.
- `budget-raise-gate` is red, as the body's `## Red checks` predicts, until the raise is approved.
- `tests / replay` (job 151086588814) is red: `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.261 over its budget 2.084]`, `1 of 206 replay checks FAILED` (`ev/ci_replay_failures.txt`). This is a CPU-time ratio on a runner, and the delta adds no production line. It is not part of this block. Whether it reproduces is for the next CI run at the repaired head.
