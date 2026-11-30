Hotfix (main red on the required `gate`, freeze exemption; proposal P-R11-REVIEW-GATE-NO-RUN).

A `pull_request_review` run's prelude sizes the fast lane with no changed list, so over the
whole suite (`FAST_SHARDS: ["1/4","2/4","3/4","4/4"]` in run 46327988009), while the head's
code run 46300540788 sized it over its diff and ran `fast (3.14, 1/3..3/3)`. `gate()` owed the
review run's own four shard names to every candidate source, so no run at the head matched and
each review-event gate at #3974's head failed `tests: no run at this head judged base 'main'`
beside the green pull_request gate 46300542922; that newest red blocked the merge.

`tools/ci/gate.py`: a new `owes(r, unit)` gives the job names a candidate run owes for a unit.
For this run it is unchanged (the prelude's claimed shards). For another run the fast lane is
`shards.owed_fast` over that run's own listing: every `K/N` of its one `N`, else the unsharded
job. Fail closed, as before: a listing missing a shard still owes it, and shards of two counts
owe the unsharded job, which that run never lists. `fresh()`, the source pick and the per-job
verdict all read `owes()`. Nothing else moves: the prelude claim is still refused when it is not
`1/N..N/N`, and this run's own unit still owes its own claim.
`dev/audit/harnesses/r10_ci_gate_core.py`: mutant M27's anchor follows the call's new shape
`fresh(r, unit)` (it read NOT RUN, so it counted as a survivor).

## Head

dd290d41b85a0e2fa4c1c7fc72a30b9df26957de

## Mutation proof

Five mutants of the fix, each run against `python3 -I tools/ci/gate.py --self-test`, all killed:
- M1 every run owes this run's count (`fast if True`), which restores the defect: red on
  "#3974: a review gate judges the code run's 3 shards, not its own prelude's 4: green"
- M2 the other run owes only the shards it lists (in place of `owed_fast`): red on
  "#3974 null: the code run's listing lacks shard 2/3: no source, red" and
  "#3974 null: shards of two counts at one run owe the unsharded job, which it lacks: red"
- M3 another run owes no fast job: red on "null: a newer failed run over an older green one is the source: red"
- M4 the verdict loop reads this run's names, not the source's: red on the #3974 green check
- M5 the source pick reads this run's names: red on the #3974 green check

`python3 dev/audit/harnesses/r10_ci_gate_core.py mutants`: `RESULT mutants=22 survivors=0`
(M27 is KILLED again after the re-anchor).

## Null control

- The unmodified tree (origin/main da9dee363d): the new self-test checks fail 2 of 137,
  "#3974: a review gate judges the code run's 3 shards ... green" with
  `got (False, ["tests: no run at this head judged base 'main'"])`, which is the live run's
  message. With the fix: 137 checks, 0 failed.
- Live replay (read-only GETs) of review run 46327988009 at #3974's head 93b78cf4, the claim
  set to its logged `FAST_SHARDS` and workset: origin/main's gate.py prints
  `FAIL ["tests: no run at this head judged base 'main'"]`; the fixed gate.py prints `PASS []`.
- A review at a head whose code run genuinely lacks a fast shard (2/3 absent), or lists shards
  of two counts, still finds no source and fails; a code run with 3/3 red is the source and
  the review gate reads `tests / fast (3.14, 3/3): failure (run 90)`. All three are self-test checks.
- Unchanged elsewhere: `prelude.py --self-test` (168, 0 failed), `shards.py --self-test` (28,
  0 failed), `sweep.py --self-test` (147, 0 failed), `r10_ci_gate_core.py replay` (output
  IDENTICAL to 1371a0a6:measure/rev/gate_replay2.txt).

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
