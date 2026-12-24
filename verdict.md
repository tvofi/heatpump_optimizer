Fix review: merge b1ba6677b1800414aff5631b3a290cc61d698e2b

bus-nonce: 722083297b92c3ae95be42b69cba45fc
pending-ci: gate

Delta review of one merge. It joins two heads that each have a merge verdict: b4f24832 (#4855, `probe/pre-4855-b4f24832-local`) and 96442c21 (the #4854 rebuild, `probe/pre-4854-96442c21-local`), which holds main 9f4fa043. It is to be the next head of #4855, after the #4854 rebuild has merged.

## The resolution

- One conflict, in `tests/features_cycle.py`: both sides had added sections at the same place. Both are kept whole and in order, each `R.check` closed. 14 checks run, where the #4854 side alone has 10.
- Checks of both sides still bite. I broke the production code four times on this head, one change at a time (`ev/mutants.txt`):
  - the refresh handle cleared above the hand-back: #4854's order check fails;
  - the hand-back in the `finally` switched off: four of #4854's checks fail;
  - the live solar reading spread over every step: #4855's #4446 check fails;
  - an unavailable weather entity given 5.0 C again: #4855's #4492 check fails.
- Production code merged without a conflict. The lines #4854 adds and removes under `custom_components/` and `tools/` are the same on top of #4855 and main as on main alone.
- `scopes.json` is #4855's, with both approved moves. No structure row is above main's.

## Measured on this head

- `tests/features_cycle.py` 14 of 14, `tests/features_actuation.py` 227 of 227.
- Class counts, each at its record: `N-stale-step-actuation` 26, `N-staleness` 14, `P11` 19, `N-swallowed-failure` 54, `N-restore-race` 17, `N-order-coupling` 5, `N-untracked-task` 9.
- `N-record-before-send` 3, `N-silent-zero` 52 and `N-unbudgeted-background` 1 are at their records too. D5 comment units: every seat under 4500, `s7` highest at 4463.
- It merges cleanly with main 9f4fa043, #4871 (1d8f7cf7) and #4843 (197f4dc9).

## Not run

- `tests/structure.py`, the other class counts, `tests/features.py`, `tests/features_inputs.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/entities.py`, `tests/stress.py` and the mutation proofs. pending-ci: gate

## Findings

- Note: merge-order: this head contains the #4854 rebuild, so that pull request merges first; pushed earlier, #4855 would show and deliver both. Carry: #4855
- Note: architecture-score: `arch-score` is red here because the body does not explain `coord_footprint` 2512 to 2522. All ten statements are #4907's; this pull request's own change adds five and removes five (`ev/coord_footprint.txt`). The body needs the line; the code does not change. Carry: #4855
