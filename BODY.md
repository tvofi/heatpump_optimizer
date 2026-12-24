The nightly's Asia/Kolkata step is red on main because a check reads a stored stamp in the wrong zone. The product is right: in Kolkata, as in UTC, a legionella window bounded at one boot is not re-opened at the next.

Red: nightly run 51476353030, job 159078539453, at `f9d635d9`, `tests/finite_boundary.py`, "a bounded instant is saved back, so no later boot re-opens its window" (#4481).

**Cause.** `dhw_legionella` and `boost` store naive wall time of Home Assistant's zone, and their `QuarantiningStore` bounds it in that zone (`naive_zone`). `_boundary_notes_arm` read every naive stamp on disk as UTC, so under Kolkata a stamp correctly bounded to the clock read 5 h 30 min ahead.

**Fix.** The arm reads each saved stamp in the zone its store declares, as the sibling `_instant_arm` does. It also drives the ISO half twice, under the configured zone and under Asia/Kolkata, so a pull request's UTC run sees this fault instead of the nightly.

Alternatives not taken: running this step under UTC, or exempting the two stores, hides the zone the step exists for; making the stores write aware stamps changes a persisted format that is read correctly today.

**Ownership.** No live roster group owns it: the store seam's group, R12-SEAM-store, merged as #4897, which added this check. R12-SEAM-test-barriers lists the file, but its brief is other barriers. This is a fix pull request of its own, under the red-nightly exception to the instrument freeze.

**Open step after the merge:** a dispatch of `nightly.yml` on `main` is the proof. It was not dispatched here.

## Head

`737c758cb197be9953130a6ebc50e71b9236a74d`, on `origin/main` `39655b098aa16dcafc527037bb3fb25d994aeedc`, measured 2026-12-24. The reproduction was run at `9737753e8f`; `tests/finite_boundary.py` and the store are unchanged between the two.

## Mutation proof

The edits are in `tests/`, outside `mutant_run.py`'s lane, so each mutant was made by hand in its own checkout of this head. The arm was run alone under each zone. "Reds" is the whole arm's list.

| mutant | configured UTC | configured Asia/Kolkata |
|---|---|---|
| none (this head) | no red | no red |
| the original #4481 defect: `QuarantiningStore.async_load` bounds but no longer saves | the #4481 check, 39 stamps under UTC and 39 under Kolkata | the #4481 check, 78 stamps under Kolkata |
| the fix's own revert: the reader takes naive stamps as UTC again | the #4481 check, 4 stamps, all under Kolkata | the #4481 check, 8 stamps |

The 4 are `dhw_legionella:last_cycle`, `last_attempt`, `__instant_probe` and `boost:__instant_probe`, the nightly's own list. The configured-Kolkata counts double because that run drives the same zone twice.

Moving the arm's frozen clock from 12:00 to 05:00 and to 20:00 UTC (the second is the next day in Kolkata) gives the #4481 check the same verdict for this head and for both mutants, in both zones.

## Null control

At `9737753e8f`, before the fix, `tests/finite_boundary.py`: UTC 153 of 153 pass; Asia/Kolkata 1 of 153 fails, the check above, with the same 4 stamps. The arm alone gives the same split at 05:00 and at 20:00 UTC.

The product, by a two-boot probe through the real legionella loader at `9737753e8f`. `last_cycle` is stamped 400 days ahead, booted at T, then at T + 3 h; the figure is the age the loader reads. An age of 3 h at the second boot means the window was not re-opened.

| zone | T (UTC) | boot 1 | boot 2 | boot 2 with the save removed |
|---|---|---|---|---|
| UTC | 05:00 | 0 h | 3 h | 0 h |
| UTC | 20:00 | 0 h | 3 h | 0 h |
| Asia/Kolkata | 05:00 | 0 h | 3 h | 0 h |
| Asia/Kolkata | 20:00 | 0 h | 3 h | 0 h |

What the check does not decide: it takes the store's declared `naive_zone` as the zone its loader reads in, as `_instant_arm` does. A store declaring the wrong zone is not caught by it, before or after.

## Figures

- `TZ=UTC PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `TZ=Asia/Kolkata HASTUB_TZ=Asia/Kolkata PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` -> `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/entities.py` -> `ALL 3295 ENTITY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=24 controls_run=21 void=2 failed=0`
- `python3 tests/closure.py select --diff origin/main --workdir "$D"` -> 4 scripts in scope: the three above and `tests/finite_boundary.py`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`; no budget is raised

Cost of the second zone: the arm alone took 1.9 s before and 2.0 s after, one run each, process start included.

## Red checks

`none` on this branch. The red it answers is the nightly's Kolkata step. Process state (c): #4897 passed its gate as written, and no pull-request lane configures the suite with a zone other than UTC (`HASTUB_TZ` is set in the nightly alone). The cheaper detector is the Kolkata drive added here, about 0.1 s a run.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
