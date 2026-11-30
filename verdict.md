Fix review: merge 71e3f1eb58b693926891238c3e82b85df4655a42

bus-nonce: 1424396c3e67ca2bc4d89b4f63419afd
pending-ci: gate

## Scope

Round 11 on #3872: ten verdicts came before this one, and the last `merge` was at `1dad6a1d4a`. `review_carry.py 1dad6a1d4a 71e3f1eb58` prints `FRESH-REVIEW`, so this round reviews the delta (fix-review.md step 12). Against the last merge verdict, the PR's own diff (each side's diff from its own merge base) changed in these places:
- Production: the `diagnostics.py` import line, now the union with main's `fault_log`/`flow_anchor`. The `entry_config.py` `heat_pump_fault_entity` slot, which main now carries (FAULT-TEXT), so this diff drops it. The carry-1 pre-fill help text in `strings.json` and the en, sv and de catalogues.
- Tests and tooling: `tests/features.py` (cec153fc97, option index), `tests/doc_claims.py::check_prefill_fault_hold`, the re-texted mutants in `dev/audit/harnesses/r11_owner_fault_hold_mutants.py` (the previous block, `mutants-stale` at `39e7f7d13e`), merge resolutions in `tests/features_plan.py` and `tests/features_frozen_budgets.json`, and the ledger files.

None of the production delta puts reviewed behaviour at a risk CI would miss, so the review was not widened.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 71e3f1eb58` rc=0 against origin/main `d26de73cc4` (`ev/merge_tree.txt`).
- RESULT previous block resolved: at this head the fixer harness `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD` reads `BASELINE 0 failing`, `RESULT mutants=41`, `RESULT survived=0`, with no STALE line (`ev/fixer_harness_mutants.log`, 10m10s). That is the body's figure.
- RESULT own mutants: the reviewer's 8 mutants, none on the fixer's list, run through the same block runner (`ev/own_mutants.py`, `ev/own_mutants.log`): `RESULT mutants=8`, `RESULT survived=0`. Each was killed: latch hass/entity not recorded (1 failing), `latch.holding` never set (13), a `frost` step escaping `device-fault` (1), the cut-off asking `frost_off` before the fault consult (1, the body's M4), the arbiter reading `held` instead of consulting (17), `_fault_stands` keeping `space_before` (1), `observe` dropping the pass's `faulted` (3), and `gate` taking a None into the consult (1).
- RESULT merge resolutions: `git show --remerge-diff 616aa06006` matches the body's account. `tests/features_plan.py` keeps the T2x block first and main's R11-OUTSIDE-HONEST-DHW-RUNS section unchanged. `tests/features_frozen_budgets.json` `lines` is 106473 = 105871 (main) + 602. `71e3f1eb58` and `7c0e8fc693` resolve only ledger files through the driver.
- RESULT ratchets at this head (`ev/cheap_checks.txt`): `STRUCTURE RATCHET PASSED`; `FEATURES FREEZE: HOLDS (0 refusal(s))`; `tools/audit/archscore/score.py --diff 1b4070dfd4 HEAD`: `dS +0.0006 IMPROVES`, `coord_footprint 2486 -> 2485`, the body's figure. `wc -l tests/features.py` reads 106473 at the head and 105871 at the merge base, so the raise is +602 as stated.
- RESULT claims: three-dot `tests/golden/` adds only the `config_flow` claim and its fixture leaves, and `card_claimed_drift.txt` is untouched. `env_drift.py --all` was not re-run here: CI's lane carries it.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched three-dot.
- Red checks at this head (check-runs API): `budget-raise-gate / budget-raise-gate` reads `REFUSED: tvofi's approval is on cb91f625fd36, not this head 71e3f1eb58b6`, `budget_raises=2`. It is in the owed set and answered in the body's `## Red checks` (owner-approval gate, red by construction; the gate is the detector). The approval follows this verdict. `gate` aggregates the others. `tests / nightly-ha (2025.2.0)` and `tests / nightly-status` are outside `merge_train.py owed-reds`, so neither is owed an answer.
- CI: `merge_train.py classify 71e3f1eb58 --pr 3872` was polled every ~77 s from 15:28 to 15:59 UTC and read `WAIT ... pending: gate red: none` throughout (`ev/classify.log`). At the last read, `tests / closures`, `tests / mutation`, `tests / replay`, `tests / coverage-ratchet` and `tests / graders-head-copy` were still running. Hence `pending-ci: gate`.
- Not re-derived by this seat: the Darwin gate figures in `## Figures` and the per-merge #1218 and D6 counts of earlier heads. CI's lanes at this head carry them.

## Findings

none
