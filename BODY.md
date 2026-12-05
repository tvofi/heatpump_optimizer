Mutation-test debt for `custom_components/heatpump_optimizer/drift.py` (R11-MUTPIN-drift). This lands the two pins that the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/drift` of 154ff3d78a). They were applied with `mutation_table.apply_drained` against this tree, which returned `changed`. drift.py is not among the paths main changed since 004f30d3f5, so both pins re-keyed unchanged. Four new checks kill the four sites that no closure driver killed. They sit in a new span of `tests/features_model.py`, and their kills are recorded under `killed_by` by `mutation_table.apply_pins`. The model seam script is the home because `features_freeze.py`'s module table puts `drift` in the model seam (`--seam tests/features_model.py` prints `model` for the span). `tests/features.py`, where the older CUSUM checks sit, is frozen. A first cut that appended the checks there was refused by `tests/entities.py`'s freeze check (106489 lines against the manifest's 106452) and moved here. Kill rate: 6/6 sites in scope killed and pinned; 0 equivalent, 0 gap. I re-measured at the merge base: the six unpinned sites are the six the box drew, at the same lines (`git diff 004f30d3f5 3f27f27d60 -- custom_components/heatpump_optimizer/drift.py` is empty), and no other PR pinned any of them.

The four survivors and what now kills each:

- `Cusum.update CMP_BOUND b55cebf2` (drift.py:228, `self.stat >= self.threshold` to `>`): a statistic landing exactly on the threshold did not trip. Check: `Cusum(threshold=1.5, drift=0.25, side=-1).update(T, -1.75)` returns True, and the detector is tripped at stat exactly 1.5. The values are dyadic, so the total is exact.
- `Cusum.update CMP_BOUND 6f85c405` (drift.py:236, `self.stat <= release_at` to `<`): a statistic decaying exactly onto the release level did not release. Check: the same detector fed `+0.875` returns True and is released at stat exactly 0.375 = 1.5 / 4. This is the survivor register's one drift.py row. `record_survivors` keeps a row only while its anchor is unpinned on the same `old` text, so the next ledger push retires it. This PR leaves `tests/mutation_survivors.json` untouched rather than editing the nightly writer's file.
- `Cusum.release_if_starved GUARD_OFF 018f1e9d` (drift.py:304, `if not self.tripped:` to `if False:`): an untripped detector fed 10 h ago was "released as stale". It returned True, zeroed its statistic and wrote evidence. Check: it returns False, stays untripped, and keeps a positive stat and unchanged evidence.
- `Cusum.release_if_starved RETURN_DEL 7d8da489#2` (drift.py:310, the `return False` after `self.last_fed = now` to `pass`): a tripped detector with no feed history fell through to the gap test. At a window of 0 h, that test released it on first sight. Check: `release_if_starved(T, 0.0)` on a loaded `{"stat": 2.0, "tripped": True}` payload returns False, stays tripped and starts the clock at T. The existing `_cu8` check uses the production window of 6 h and cannot separate the mutant, because the elapsed gap is 0 s < 6 h on either path.
  Alternative considered: an `equivalent` triage, on the grounds that the one production caller (coordinator.py, `VENT_CUSUM_STARVE_HOURS` = 6.0) never passes a window ≤ 0. Rejected because `max_gap_hours` has no documented domain. The method's docstring promises to "start the clock now rather than releasing on a guess" with no condition on the window, and a killable mutant is not triaged (fixer.md step 17).

D12 combination matrix: n/a. No `custom_components/` or `www/` line changes, so no production behaviour moves, and every golden is untouched by construction. The checks drive the `Cusum` primitive alone, which reads no D12 axis: the open-window and COP-health detectors construct it identically on every setup.

## Head

e63428b3cf266a23a565e47af128d5d752d9cae8, merge base 3f27f27d600a4427b574d282377658979ecb700f (= origin/main at 2026-12-05T23:49Z).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/features_model.py'`. The spec holds the four survivors' own mutants (`old` = the source line, `new` = `>`, `<`, `if False:`, `pass`). Run at the head:

```
mutant_run: per-mutant timeout 60s = max(60, 3 x max(tests/features_model.py recorded 2s, this host's baseline 1.2s))
SURVIVED NULL
KILLED L228_CMP_BOUND
KILLED L236_CMP_BOUND
KILLED L304_GUARD_OFF
KILLED L310_RETURN_DEL
```

The same spec and command at the merge base 3f27f27d60, without the new checks:

```
SURVIVED NULL
SURVIVED L228_CMP_BOUND
SURVIVED L236_CMP_BOUND
SURVIVED L304_GUARD_OFF
SURVIVED L310_RETURN_DEL
```

So each kill belongs to the new checks. Which checks each mutant fails, from a run of the script with each spec mutant applied in turn:
- L228: the trip-edge check, plus the release-edge check downstream of it, because the detector never trips.
- L236: the release-edge check only.
- L304: the untripped-starvation check only.
- L310: the zero-hour first-sight check only.

The two drained pins carry the box's own measurement in their `reason` (`seats/drift/drain.log`): `stored_instant GUARD_OFF 5a78fc0c` took `tests/debug_collect.py` to failed=6, and `Cusum.update RETURN_DEL 96c9f042` took `tests/typing_ruler.py` to failed=1.

## Null control

The NULL mutant (no edit) SURVIVED at both ends above. The unmutated head passes `tests/features_model.py` (`ALL 45 FEATURE CHECKS (MODEL SEAM) PASSED`), the four new checks among them. The drain's own null control, `drift.py:25 NULL_COMMENT`, survived every driver (`seats/drift/drain.log`).

## Figures

- drift.py unpinned sites, base 6 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'UNPINNED custom_components/heatpump_optimizer/drift.py' | grep -c .` per operator. CMP_BOUND 2 -> 0 (6 listed), GUARD_OFF 2 -> 0 (21 listed), RETURN_DEL 2 -> 0 (17 listed); BOOLOP 0 -> 0 (5 listed), CLAMP_DROP 0 -> 0 (7 listed), CONST 0 -> 0 (3 listed); RAISE_DEL lists no drift.py site. The 59 listed equal `mutation_table.inventory()` filtered to the module. Null control for the count: the base reading of 6, which a rule missing the sites would read as 0.
- Kill rate: 6 killed / 6 in scope (2 drained, 4 new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED drift.py rows of `--list` over every listed operator.
- Survivor rows for drift.py: `grep -c heatpump_optimizer/drift.py tests/mutation_survivors.json` reads 1 at base and head (`Cusum.update CMP_BOUND 6f85c405`, pinned here, retired by the next `record_survivors` push). `survivor_triage/drift.py/` holds 1 row at base and head (`Cusum.update CMP_BOUND e39c0286`, equivalent, untouched).
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Freeze: `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`; `tests/features.py` is byte-identical to the merge base (`git diff 3f27f27d60...HEAD -- tests/features.py` empty).
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/features_model.py` `ALL 45 FEATURE CHECKS (MODEL SEAM) PASSED`, each rc=0 at the head.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
