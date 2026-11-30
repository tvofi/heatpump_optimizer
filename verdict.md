Fix review: merge 292cf8581e278974e72e7bb4899ad0e403aa46fe

bus-nonce: 99392b722c2a7d849fc082a92f479e25
pending-ci: gate

## Review scope

Round 8 for #3872. The last `merge` verdict was round 7, at `1dad6a1d4a`. `review_carry.py 1dad6a1d4a 292cf8581e` prints `FRESH-REVIEW` (`ev/review_carry.txt`), so this round reviews the delta `1dad6a1d4a..292cf8581e`. The branch's own commits in that range are `dfb2f028f5`, which adds `fault_hold.py` to `tests/features_surface.py`'s closure, `c162078be5`, which adds the failing pin `tests/doc_claims.py::check_prefill_fault_hold`, and `bd884fb019`, which edits the pre-fill Fault alarm text in strings.json, en/sv/de and `docs/configuration.md` (carry 1, flag-prefill-reach). Everything else in the range is a main merge.

I compared the PR's own `custom_components/` diff at the two heads, each against its own merge base (`ev/prod_interdiff.txt`). It differs in three places only:
- `diagnostics.py`'s import line now unions main's `fault_log, flow_anchor`.
- The `heat_pump_fault_entity` slot in `entry_config.py` left the PR diff because main has it now (`origin/main:entry_config.py:147`).
- The pre-fill strings changed.

No reviewed functionality is at risk from these, so I did not widen the scope.

## Notes

- Note: re-cut: this is round 8. fix-review.md says a re-cut is owed from the fourth review. Since round 7's `merge`, the rounds have come from main merges and a carry build, not from blocks on this fix. Carry: dismissed: orchestrator's call, as recorded at round 7
- Note: body-stale: `## Mutation proof` still says the 41/0 figure holds with "production unchanged since" `d8961f7a99`. At this head the committed harness stops at STALE (see Findings). `## Red checks` answers `tests / fast (3.14, 2/4)` at `e66942f968`, not at this head, but the failure at this head is the same check (below). Carry: dismissed: paperwork; both figures re-derived at this head here

## Findings

- Residual: `dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD` still exits 2 at this head, the same as round 7. It runs 23 mutants, all KILLED, then prints `STALE ledger faulted mark (pump_arbiter.py): the mutant's text is not on this tree once` (`ev/mutants.txt`). The seventh merge rewrote three of its mutant texts: `_observe`'s `duty_ledger.observe` call, `_write_supply`'s gate expression and the cut-off `arm` call. I wrote my own copy, `ev/reviewer_mutants_patched.py` (disclosed per fix-review.md step 9; `ev/reviewer_patch.diff`). It re-points those three texts to the head's lines with the same mutation each, and `SKIP=23` runs mutants 24 to 41. It reads `BASELINE 0 failing`, 18 KILLED, `RESULT mutants=41`, `RESULT survived=0`, rc=0 (`ev/mutants-rest.txt`). That makes 41 of 41 killed at this head. Carry: dismissed: per-group proof instrument, re-proven at this head by the disclosed reviewer copy in ev/; it fails loudly (exit 2), never vacuously, and no later stage runs it

## Red checks

- `tests / fast (3.14, 2/4)` at this head (job 141632281194, `CLAIM_HEAD: 292cf8581e…`) is red. The cause is `tests/entities.py` `1 of 2821 ENTITY CHECKS FAILED`: "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)", `FAIL arch: only the pair runs, and its accounting passes: rc=0 ran []` (`ev/fast2of4_fail.txt`). This is the same check and the same failure line that the body answers at `e66942f968` as inherited from main's lane: #3973 and #3975 fail it too, and this diff touches neither `tools/ci/` nor `run_part`. The delta since round 7 adds no file that check reads. Cheaper detector: none attributable to this branch; the owner is the group fixing the shard-2 run_part accounting. `merge_train.py classify` reads `red: none` throughout (`ev/classify.log`).

## Evidence

- Head reviewed: `ev/HEAD.txt`. `git merge-tree --write-tree origin/main 292cf8581e` exits 0 with origin/main `4c44f71788` (`ev/merge_tree.txt`). Merge base: `7a9d34db47`. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current (`ev/cheap.txt`).
- Carry 1's failing-first pin, re-run by `ev/prefill_one.py`, which runs only `check_prefill_fault_hold` from each ref's own tree:
  - At `c162078be5` and at `bd884fb019^` it reads `FAIL every pre-fill Fault alarm row names Fault hold and its 10 minutes` (strings.json, en, … lack it), `failures 1 of 2`.
  - At the head it reads `failures 0 of 2`.
  - Full `tests/doc_claims.py` at the head: `ALL 447 checks PASSED`, rc=0 (`ev/doc_claims_head.txt`).
- Reviewer mutants on the new pin, each applied to a copy of the head (`ev/prefill_mutants.txt`). All four are killed:
  - Dropping the sv `modbus_prefill` sentence fails with `translations/sv.json:options.modbus_prefill: lacks 'Felpaus' or '10 minuter'`.
  - Replacing de's label with `Fault hold` fails on both de rows.
  - Changing the docs pre-fill row to `15 minutes` fails on `configuration.md`.
  - `FAULT_HOLD_AFTER = 11 min` fails on every catalogue row. This shows the minutes come from `fault_hold.FAULT_HOLD_AFTER`, not from a literal.
- Mutation proof of the fault hold itself at this head: 41 of 41 killed (Findings; `ev/mutants.txt` plus `ev/mutants-rest.txt`).
- Claims (step 4): `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 7a9d34db47` reads `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`, rc=0 (`ev/env_drift.txt`). The three-dot diff of `tests/golden/claimed_drift.txt` is the one `config_flow` claim line, and `card_claimed_drift.txt` is untouched (`ev/cheap.txt`).
- Versions (step 5): the three-dot diff of `VERSION`, `manifest.json` and `RELEASE_NOTES.md` is empty.
- Budgets (step 14):
  - `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
  - The raise in `tests/features_frozen_budgets.json` is `lines` 105814 -> 106416 plus the one span id. `wc -l tests/features.py` reads 106416 at the head and 105814 at the merge base, and `git diff --numstat` reads `609 7`, net +602. That is exactly the file's growth, the same +602 round 7 measured.
  - `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - The delta adds no line to `tests/features.py`, so round 7's reading of the payments stands. I found no payment the body missed.
  - The raise needs the owner's approval, or approval under a mandate (0013). This verdict does not approve it.
- Closures: `dfb2f028f5` adds `fault_hold.py` to `tests/features_surface.py`'s measured closure. `tests / closures` and `tests / closure-scope` are green at this head (packet digest).
- Steps 6 and 16: the delta adds no actuator write and no refusal. Round 7's sibling-site enumeration and its release reading stand for the unchanged production code.
- carry_audit at the head (packet): `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`.
- CI: `python3 tools/audit/seat/merge_train.py classify 292cf8581e278974e72e7bb4899ad0e403aa46fe --pr 3872`, polled every ~75 s from 05:54 to 06:24 UTC (`ev/classify.log`). Every reading was `WAIT 292cf8581e278974e72e7bb4899ad0e403aa46fe pending: gate red: none`, hence `pending-ci: gate`. The packet's digest also shows red `tests / replay`, `tests / nightly-ha (2025.2.0)`, `tests / nightly-status` and `prelude`. None of these is in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so none is answered or blocks.
- I did not re-run the gate or the full `tests/features.py`. CI's heavy runs are cited instead.
