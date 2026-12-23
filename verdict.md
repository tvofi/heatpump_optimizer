Fix review: blocked a1f7a189d92bab067bd0b42a51561971c582be04 harness: two gate self-checks go red with this diff on current main: product_reads HOLD_MODULES lacks disinfection and pump_mode; class_ratchet P11 19 to 20 and N-swallowed-failure 56 to 58

Third review round of this PR: the delta over `dd75ca236c959c790246643242417391292970fa`, i.e. the resolutions of the merge with `8eddad6c23`, and the open finding of `verdict/4854`. The resolutions are right and the old finding is closed. The block is two reds that appear when this diff meets instruments main gained since. Both reproduce on dd75ca236c merged with main `e24da1b7f0` alone, without the batch. No production defect was found.

## Block

1. **`tools/audit/product_reads.py --self-test` fails.** "every module with a log_held site in d16-writes is in HOLD_MODULES: got ['disinfection', 'pump_mode'], want []". It passes (87 arms) at `8eddad6c23` and at main `11aa1bc382`. This PR adds the `log_held` calls in both modules. The `self-tests-outside-seat` lane is therefore red, as part e of the stand-in run reports. Remedy, tried on a copy: add both names to `HOLD_MODULES`; the self-test then passes, 87 arms. When #4831 lands, its symbol records may need the new sites too; not checked.
   Carry: dismissed: repaired in this pull request, no later stage is involved

2. **`tests/class_ratchet.py` counts three new seams.**

   | tree | N-swallowed-failure (recorded 54) | P11 (recorded 19) |
   |---|---|---|
   | main `11aa1bc382` | 56 | 19 |
   | `8eddad6c23` | 56 | 19 |
   | this head | 58 | 20 |
   | `dd75ca236c` + main `e24da1b7f0` | 58 | 20 |

   The 54 to 56 is on main already and is not this PR's.
   - N-swallowed-failure: `pump_arbiter._write` and `pump_arbiter.switch_supply`. Both do warn. The enumerator reads a bare `log_held(...)` and not `log_latch.log_held(...)`. Tried on a copy: importing the name (`from .log_latch import log_held`) returns the count to 56, with `features_actuation` and `features_cycle` green.
   - P11: `coordinator._actuate_plan`, where `held.step_pending = await self._async_step_tail()` follows the actuation. As I read it this is a retry flag and not a record of a landed write, but the ratchet asks that the seam be closed or named as not one, and neither is done. Closing it is the fixer's choice.
   Carry: dismissed: repaired in this pull request, no later stage is involved

## Resolved from the previous round

- Stress measurement: `probe/r12-stress-main-r2` reads HOST on both graded rows for `dd75ca236c` over six runs, three per tree (sweep median 65.42 against main's 65.33 to 65.95; shoulder/tariff+pv+cycle 294.1 against 286.3 to 296.3). The dispatch had asked for 12 paired runs; the current brief cites this probe. The shoulder row is above main in all three pairs, inside main's range.
- Its finding on `review_packet.py render`. Carry: dismissed: outside this diff and already reported to the orchestrator

## Resolutions

- Every file's patch against `8eddad6c23` equals the PR's own patch against the merge base `733cc7fc7f`, except `pump_arbiter.py` (the one import line) and `tests/structure_budgets.json` (merged by its driver). `structure.py` passes at this head.
- The import line holds both `log_latch` and `manual_plan`. In `tests/entities.py` the seven entries are gone and `circulation.command` and `disinfection.release` remain.
- `VERSION`, the manifest, the notes, `tests/golden`, `dev/governance`, `.github` and `tools` are untouched. `git merge-tree` against main `e24da1b7f0` is clean; `env_drift.py --claims-only` is ok.

## Evidence

- Suites at this head, no failure: `features_model`, `features_actuation`, `features_cycle`, `guard_pins`, `wood_advisor`, `structure` (counts in `ev/suites_h54.log`).
- The first reviewer's drop-out probe, unmodified: both kinds answer [False, True] and send once at the next boundary; nulls [True], 0.
- Reviewer's mutants, hand-made on copies of this head: 7 of 7 killed, the inert edit green (`ev/mutants.log`). They cover both `send_failed` lines, `stale=True`, the valve's owed write, the cycle's hand-back, `_land`'s delivery check and the release's owed answer.
- Note: paperwork: the body's `## Unpinned sites` lines were taken at another head; the two coordinator rows read (7548, 7580) point at other code here. Re-key with `ci_predict.py --rekey-body`. Carry: dismissed: a body edit in this pull request
- Batch note, not this PR's: `stress.py`'s "shoulder: cheaper than holding the setpoint" fails in the batch, 4.762 against 3.958. That cost is 3.717 on main and up to #4842's merge `0cef5d1fad`, and 4.762 from #4871's merge `7f5b19fa51` on, the same with and without #4859 and #4854. Carry: dismissed: another pull request's plan change, #4871, reported here to the orchestrator
- pending-ci: gate. No check run exists at this head. The stand-in runs of the batch tree were read for parts a, b, d and e; I found no result for parts c and f.
- #4859 was not reviewed: the inbox handed it to job pre-t3c-216040cb.
- Not run here: `features.py`, `features_plan.py`, `entities.py`, the stress sweep, `arch_score.py`, the finders' harnesses and the full mutation table. The finders' harnesses were run at both ends in the first round.
