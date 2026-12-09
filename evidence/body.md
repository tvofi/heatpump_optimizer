Mutation-test debt for `custom_components/heatpump_optimizer/narrative.py` (R11-MUTPIN-narrative). The mutpin box's `mutation_table.py --drain` at 004f30d3f5 (`seats/narrative` of e4cb04c815) killed nothing: its `pins.json` is `{}` and `status` reads `skip-nothing-killed`, and `mutation_table.apply_drained(<dir>, HEAD, drain_changed(...))` at this tree returns `skip-nothing-killed` and writes nothing. It left two CMP_BOUND sites alive; two new checks in `tests/features_surface.py`, the surface seam's script (narrative is unlisted in `features_freeze.py`'s seam table, so `surface`), kill both. Kill rate 2/2 sites in scope killed and pinned; 0 equivalent, 0 gap. The survivor register (`tests/mutation_survivors.json`) and `survivor_triage/` hold no narrative.py row at base or head. Re-measured at the merge base: narrative.py is unchanged since 004f30d3f5 (`git diff 004f30d3f5 3f0c3c8393 -- custom_components/heatpump_optimizer/narrative.py` is empty), and the two unpinned sites are the two the box drew, at the same lines, pinned by no other PR.

The two survivors and what now kills each:

- `group_by_reason CMP_BOUND 52c605d5` (`if i < len(prices)` to `if i <= len(prices)`): no driver gave `build` a price list shorter than its schedule, where the mutant reads `prices[len(prices)]` and raises `IndexError`. Check: two steps of 1 kW at 1 h with prices `[2.0, 3.0]`, `[2.0]` and `[]` give (kwh, sek, hours) `(2.0, 5.0, 2.0)`, `(2.0, 2.0, 2.0)` and `(2.0, 0.0, 2.0)`: a step past the price list counts its energy and hours at a zero price.
- `build CMP_BOUND 3cefd0cc` (`entry["kwh"] < 0.05` to `<= 0.05`): no driver put a reason exactly on the noise floor, where the mutant drops it. Check: a reason at exactly 0.05 kWh is kept and one at 0.04 kWh dropped, while a zero-energy reason (`idle`, `pump_mode`) stays at 0 kWh.

D12 combination matrix: no `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction. The one axis the new checks reach is DHW (the narrative merges the space and hot-water channels); the floor check enumerates it, each row asserted on `build`'s items:

| row | space channel | hot-water channel | items (reason: kWh) |
|---|---|---|---|
| space only | 0.05 `cheap_price`, 0.04 `comfort_floor`, 0 `idle` | empty | `cheap_price` 0.05, `idle` 0.0 |
| hot water only | empty | 0.05 `dhw_preheat`, 0.04 `comfort_floor`, 0 `pump_mode` | `dhw_preheat` 0.05, `pump_mode` 0.0 |
| both | 0.03 `cheap_price` | 0.02 `cheap_price` | `cheap_price` 0.05 |

## Head

`0329ceae97302f25e1b8b578853267271b57495f` merges the authored code head `dee0557b9d21858ab3b1fe139086e10e47195176` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`dee0557b9d21858ab3b1fe139086e10e47195176` merges origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (fetched 2026-12-09T00:47Z) into the previous head `ec20279d48eef07ccd5a3e26cd47f5d6e9cefa08`; merge base now `2d1d24a48c`. `git merge-tree --write-tree --name-only origin/main ec20279d48` reported a content conflict in `tests/features_surface.py` only: both sides appended a section before the `R11-SEAM-product-text` section (this branch's R11-MUTPIN-narrative; main's R11-MUTPIN-snapshots ring-edge section and the apply_schedule / set_thermal_parameters hot-water-key sections from #4137's siblings `c5fb231727`, `08625d6d6c`, `02163db814`). Resolution keeps both, this branch's section first; only the conflict markers and the one blank line after main's opening marker were removed. No other file conflicted or changed outside main's side. Null control on the resolution: `git diff origin/main HEAD -- tests/features_surface.py` and `git diff ec20279d48 HEAD -- tests/features_surface.py` each remove 0 lines (`grep -c '^-[^-]'`); the `+` lines of `git diff 004cfc9296 <side> -- tests/features_surface.py` counted against the merged file's lines: missing 0 of 52 (this branch) and 0 of 236 (main); a dropped line would read missing >= 1.

Re-run at this head (`python3 tests/closure.py select --diff 2d1d24a48c` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`), each with `PYTHONPATH=tests/hastub`:

- `tests/features_surface.py`: `ALL 577 FEATURE CHECKS (surface) PASSED`, rc=0. Null control, each side's own version of the script run at the merged tree: ec20279d48's `ALL 545 FEATURE CHECKS (surface) PASSED`, origin/main's `ALL 575 FEATURE CHECKS (surface) PASSED`, both rc=0.
- `tests/doc_claims.py`: `ALL 461 checks PASSED`, rc=0.
- `tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`, rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `python3 tests/mutation_table.py --normalize` rewrites nothing (`git status --short` empty).
- Round vacuous probe (`vacuous_probe.py --head HEAD --base 2d1d24a48c`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`.
- Mutation proof re-run at this head, same spec and command as below: `SURVIVED NULL`, `KILLED narrative:142 CMP_BOUND`, `KILLED narrative:195 CMP_BOUND`, rc=0 (per-mutant timeout 109s; this host's baseline 17.8s).

`ec20279d48eef07ccd5a3e26cd47f5d6e9cefa08` merges origin/main `004cfc9296` into this PR's previous head. The merge conflicted in tests/features_surface.py (a sibling section appended by the main side); it was resolved by keeping both sides' additions (the two blocks are independent), and the budget file and closures were merged by the claimnotes/ledger driver. The reviewed code is otherwise unchanged.

`0453bb4ceca979b500bce62e406efc3ae35e68d5` merges the authored code head `cc12905db0a9f9a7b2c136cea4282f02d0e673c7` and then merges origin/main `356e7dca8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`cc12905db0a9f9a7b2c136cea4282f02d0e673c7` merges origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (fetched 2026-12-07T07:05Z) into the previous head `1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71`; merge base now `3deb75ef5484b98c6538d51ecb619c0946935181`. `git merge-tree --write-tree origin/main 1c1655cbba` reported a content conflict in `tests/features_surface.py` only: both sides appended a section at the script's end (this branch's R11-MUTPIN-narrative, main's R11-MUTPIN-name-match, from #4137). Resolution keeps both, this branch's section first, each closing its own `R.check(`; no other line of the PR's own code changed (`git diff 1c1655cbba HEAD -- tests/features_surface.py` adds 104 lines, main's section with its blank lines and the separating `)`, and removes 0). Every added line of each side is in the merged file: per side, the `+` lines of `git diff <merge-base> <side> -- tests/features_surface.py` counted against the merged file's lines, missing 0 of 52 (this branch) and 0 of 96 (main), non-blank lines; a dropped line would read missing >= 1.

Re-run at this head, the scripts whose closure reads `tests/features_surface.py` (`python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`), each with `PYTHONPATH=tests/hastub`:

- `tests/features_surface.py`: `ALL 516 FEATURE CHECKS (surface) PASSED`, rc=0 (509 at the previous head plus main's name-match checks).
- `tests/doc_claims.py`: `ALL 449 checks PASSED`, rc=0.
- `tests/entities.py`: `ALL 2899 ENTITY CHECKS PASSED`, rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `python3 tests/mutation_table.py --normalize` rewrites nothing (`git status --short` empty).
- Round vacuous probe (`proto/vacuous-probe`'s `vacuous_probe.py --head HEAD --base 3deb75ef54`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Mutation proof re-run at this head, same spec and command as below: `SURVIVED NULL`, `KILLED narrative:142 CMP_BOUND`, `KILLED narrative:195 CMP_BOUND` (per-mutant timeout 109s; this host's baseline 18.3s).

The figures below were measured at 093b947e4d against merge base 3f0c3c8393 (origin/main at 2026-12-06T15:31:38Z); `narrative.py` is unchanged by the merge (`git diff 3f0c3c8393 3deb75ef54 -- custom_components/heatpump_optimizer/narrative.py` empty).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`, the spec the two survivors' own mutants (`old` = the source line, `new` = the same line with its `<` moved to `<=`), run at the head:

```
mutant_run: per-mutant timeout 109s = max(60, 3 x max(tests/features_surface.py recorded 36s, this host's baseline 29.6s))
SURVIVED NULL
KILLED narrative:195 CMP_BOUND
KILLED narrative:142 CMP_BOUND
```

and the same spec and command at the merge base 3f0c3c8393, without the new checks:

```
mutant_run: per-mutant timeout 109s = max(60, 3 x max(tests/features_surface.py recorded 36s, this host's baseline 29.0s))
SURVIVED NULL
SURVIVED narrative:195 CMP_BOUND
SURVIVED narrative:142 CMP_BOUND
```

so each kill is the new check's.

## Null control

The NULL mutant (no edit) SURVIVED at both ends above. The unmutated head passes `tests/features_surface.py` (`ALL 509 FEATURE CHECKS (surface) PASSED`), the two new checks among them; the price check's first row (as many prices as steps) is the in-check null control, which reads the same under the 142 mutant. The drain's own null control, `narrative.py:42 NULL_COMMENT`, survived every driver (`seats/narrative/drain.log`).

## Figures

- narrative.py unpinned sites, base 2 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/narrative.py' | grep -c UNPINNED` per operator; CMP_BOUND 2 -> 0 (3 listed), BOOLOP 0 -> 0 (1 listed), CLAMP_DROP 0 -> 0 (1 listed), GUARD_OFF 0 -> 0 (2 listed), RETURN_DEL 0 -> 0 (3 listed); CONST and RAISE_DEL list no narrative.py site. The 10 listed equal `mutation_table.inventory()` filtered to the module. Null control for the count: the base reading of 2, which a rule missing the sites would read as 0.
- Kill rate: 2 killed / 2 in scope (0 drained, 2 new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED narrative.py rows of `--list` over every LISTED operator.
- Survivor rows for narrative.py: `grep -c heatpump_optimizer/narrative.py tests/mutation_survivors.json` reads 0; `ls tests/mutation_ledger/survivor_triage/ | grep -c narrative` reads 0.
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Scope: `python3 tests/closure.py select --diff 3f0c3c8393` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/features_surface.py` `ALL 509 FEATURE CHECKS (surface) PASSED`, each rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.

## Red checks

- `tests / nightly-status` (job 147981965572): unrelated to this diff. It reads the last concluded scheduled nightly on main (run 47957158879, `slow` failed on main head 86974a4); the fix for main's nightly is in flight in #4183, outside this pull request.
- `gate` (job 147991266339): unrelated to this diff. It refused with "run(s) [48209006347] at this head are still being judged; their gate decides", because the code run at this head had not concluded; the gate re-judges at this head once that run concludes.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none





