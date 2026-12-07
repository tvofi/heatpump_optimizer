Mutation-test debt for `custom_components/heatpump_optimizer/snapshots.py` (R11-MUTPIN-snapshots).

This PR lands the four pins that the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/snapshots` of 786ee0d42a). They were applied with `mutation_table.apply_drained` against this tree, which returned `changed`. snapshots.py is byte-identical between 004f30d3f5 and the head (`git diff --quiet 004f30d3f5 HEAD -- custom_components/heatpump_optimizer/snapshots.py` exits 0), so all four re-keyed unchanged.

Five new checks kill the five sites that no closure driver killed. Their kills are recorded under `killed_by` through the same `apply_drained` call, fed this branch's own `mutant_run.py --spec` measurement.

The checks sit in a new span at the end of `tests/features_surface.py`. `tests/features.py` is frozen (`dev/audit/harnesses/features_freeze.py`). A first cut that extended the #42 block there was refused by `features_freeze.py --check` (`106514 lines, above the 106452`) and moved. `snapshots` is not in the freeze's module table, so the span's home is `surface`: `features_freeze.py --seam tests/features_surface.py` prints `surface` for it. `snapshots.py` is in `tests/features_surface.py`'s recorded closure in `tests/closures.json`.

Kill rate: 9 killed / 9 sites in scope (4 drained, 5 new checks), with 0 equivalent and 0 gap. I re-measured at the merge base 8a9c9a5e5. Its nine unpinned snapshots.py sites are exactly the nine the box drew (four killed, five survived), on the same anchors and `old` text. No other PR pinned any of them, and none moved.

What now kills each of the five survivors:

- `<module> CONST ad6e2476` (`RING_SIZE = 8` to `16`). The existing features.py check compares the ring to `RING_SIZE` itself, so it follows the mutant. Check: 120 days of weekly takes keep exactly 8 snapshots, and a stored ring of 16 loads back as 8. The 8 is a literal, from README.md's "the last eight are kept".
- `SnapshotRing.observe_bias CMP_BOUND c96c879e` (`abs(float(bias)) > BIAS_BAND_C` to `>=`). Check: seven days at bias exactly `-BIAS_BAND_C` count no day and raise no alarm, which matches `best_restore`'s in-band rule (`abs(bias) > BIAS_BAND_C` skips). The control in the same check is seven days at `math.nextafter(BIAS_BAND_C, 1.0)`, which do raise the alarm.
- `SnapshotRing.best_restore BOOLOP f70f59c9` (`self.alarmed and self._streak_started` to `or`). Check: during a streak still short of `BIAS_TRIP_DAYS`, with no alarm raised, a snapshot taken inside the streak is still the newest restorable one. The docstring limits the streak filter to "During an active alarm". Under the mutant, restore falls back to the older snapshot.
- `SnapshotRing.best_restore CMP_BOUND c2b4c0a7` (`taken_day >= self._streak_started` to `>`). Check: during an alarm, a snapshot taken two hours into the streak's first day is skipped for the older one. "Only snapshots taken BEFORE the out-of-band streak began qualify", and that day's bias was already out of band. Under the mutant, restore hands back the streak-day snapshot.
- `SnapshotRing.best_restore GUARD_OFF d44ac013` (`if accuracy is not None:` to `if False:`). Check: a snapshot whose accuracy field is malformed (`"CORRUPT"`) logs exactly one `Skipping snapshot` warning naming its `taken_at`. One whose accuracy is absent (`None`) logs none. Both return `None`, as the docstring's "skipped with a warning" states. Under the mutant, no warning is logged.

D12 combination matrix: n/a. No `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction. `SnapshotRing` reads no D12 axis: it is pure bookkeeping over learner payloads and a bias float, built identically on every setup.

## Head

`47f3d8bcee468dc6a867b4b7e425dc2ddfa44565`: a merge of origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (read 2026-12-07T06:58Z) into the previous head `b5128c7290647d642d044dc26d8c5bd0954e53b2`, which GitHub read `dirty`. `git merge-tree --write-tree origin/main b5128c72` reported a content conflict in `tests/features_surface.py` alone: main appended the `R11-MUTPIN-name-match` section at the same place this branch appended the `R11-MUTPIN-snapshots` section. The resolution keeps both sections whole, snapshots first, each closing its own last `R.check(`. No other line of the PR changed.

Union check, rule: for each side, the lines that side added to `tests/features_surface.py` against the merge base (`git diff <base> <side> -- tests/features_surface.py | grep '^+[^+]'`, sorted unique), less the merged file's lines (`comm -23`), counted. It reads 0 for `b5128c72` and 0 for `origin/main`; the null control is the same count against main's own file, which misses this branch's section and reads nonzero. The merged file parses (`ast.parse`) and holds no conflict marker (`grep -c '^<<<<<<<\|^=======\|^>>>>>>>'` reads 0).

Scripts whose closure reads the file, rerun at `47f3d8bc` under `PYTHONPATH=tests/hastub`: `python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`. `tests/features_surface.py` rc=0, `ALL 519 FEATURE CHECKS (surface) PASSED` (509 of this branch plus main's 10 name-match checks); `tests/doc_claims.py` rc=0, `ALL 449 checks PASSED`; `tests/entities.py` rc=0, `ALL 2899 ENTITY CHECKS PASSED`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

The figures below were taken at `1ae15ac81a` against merge base `8a9c9a5e54`; the merge changes no line of the snapshots section or of `snapshots.py`, so they stand as measured there.

## Mutation proof

The spec holds the five survivors' own mutants. Each `new` is the text `mutation_table.inventory()` draws for the anchor: `RING_SIZE = 16`, `>=`, `or`, `>`, `if False:`. The command:

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`

At the head (02163db814, whose features_surface.py equals the head's):

```
mutant_run: per-mutant timeout 109s = max(60, 3 x max(tests/features_surface.py recorded 36s, this host's baseline 31.6s))
SURVIVED NULL
KILLED module_CONST_ad6e2476
KILLED SnapshotRing.observe_bias_CMP_BOUND_c96c879e
KILLED SnapshotRing.best_restore_BOOLOP_f70f59c9
KILLED SnapshotRing.best_restore_CMP_BOUND_c2b4c0a7
KILLED SnapshotRing.best_restore_GUARD_OFF_d44ac013
```

The same spec and command at the merge base 8a9c9a5e5, without the new span:

```
SURVIVED NULL
SURVIVED module_CONST_ad6e2476
SURVIVED SnapshotRing.observe_bias_CMP_BOUND_c96c879e
SURVIVED SnapshotRing.best_restore_BOOLOP_f70f59c9
SURVIVED SnapshotRing.best_restore_CMP_BOUND_c2b4c0a7
SURVIVED SnapshotRing.best_restore_GUARD_OFF_d44ac013
```

Which check each mutant fails, with each spec mutant applied in turn to a `git archive` copy of the head and `tests/features_surface.py` run. Every mutant fails exactly 1 of 509, and it is the check written for that mutant:

- CONST: `the ring keeps the last eight weekly snapshots, taken or loaded  [taken 16, loaded 16]`
- observe_bias CMP_BOUND: `a bias exactly on the band edge never counts toward the drift alarm; one ulp over does  [edge alarmed=True days=7; over alarmed=True]`
- BOOLOP: `before the alarm raises, restore keeps a snapshot taken inside the streak  [alarmed=False streak='2026-01-16' restore={'older': True}]`
- best_restore CMP_BOUND: `during an alarm, a snapshot taken on the streak's first day is skipped for an older one  [alarmed=True restore={'streak_day': True}]`
- GUARD_OFF: `restore warns once on a malformed accuracy field and never on an absent one  [malformed warned [], absent warned []]`

The diff adds no production line, so there is no `LINE_REVERT` of a fix to run. The four drained pins carry the box's own measurement in their `reason`:

- `best_restore RETURN_DEL d7923b87` and `observe_bias RETURN_DEL 96c9f042` each took `tests/typing_ruler.py` to failed=1.
- `observe_bias GUARD_OFF dae67f9d` took `tests/features.py` to failed=12.
- `from_dict GUARD_OFF 0be8af51` took `tests/features.py` to failed=2.

## Null control

The NULL mutant (no edit) SURVIVED at both ends above. The unmutated head passes `tests/features_surface.py` (`ALL 509 FEATURE CHECKS (surface) PASSED`), the five new checks among them. The band-edge check carries its own control, one ulp over the edge, which does raise the alarm. The warning check carries one too: an absent accuracy field, which does not warn.

## Figures

- snapshots.py unpinned sites, base 9 -> head 0. Rule: `python3 tests/mutation_table.py --list <KIND> | grep -c 'UNPINNED custom_components/heatpump_optimizer/snapshots.py'`, per operator:
  - BOOLOP 1 -> 0 (5 listed)
  - CMP_BOUND 2 -> 0 (5 listed)
  - CONST 1 -> 0 (4 listed)
  - GUARD_OFF 3 -> 0 (21 listed)
  - RETURN_DEL 2 -> 0 (11 listed)
  - CLAMP_DROP 0 -> 0 (1 listed)
  - RAISE_DEL lists no snapshots.py site.

  The 47 listed equal `mutation_table.inventory()` filtered to the module. Null control for the count: the base reading of 9, which a rule that missed the sites would read as 0.
- Kill rate: 9 killed / 9 in scope (4 drained, 5 by new checks); equivalent 0; gap 0. Sites in scope are the base's UNPINNED snapshots.py rows of `--list` over every listed operator.
- Survivor register rows for snapshots.py: `grep -c heatpump_optimizer/snapshots.py tests/mutation_survivors.json` reads 2 at base and head (`<module> CONST ad6e2476` and `SnapshotRing.observe_bias RETURN_DEL 96c9f042`). The brief's snapshot counted 1. Both anchors are pinned here. `record_survivors` keeps a row only while its anchor is unpinned on the same `old` text, so its next push retires both. A dry run of `record_survivors` over `seats/snapshots` against a copy of the register drops exactly these two rows. The file is left to that writer, not hand-edited.
- `survivor_triage/snapshots.py/` does not exist at base or head (no triage owed).
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head prints `NORMALIZED ... 0 retired key(s)` and leaves `git status --short` empty.
- Freeze: `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py` is byte-identical to the merge base (`git diff 8a9c9a5e5...HEAD -- tests/features.py` empty).
- `python3 vacuous_probe.py --repo . --head HEAD --base 8a9c9a5e5 --body BODY.md` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Scope: `python3 tests/closure.py select --diff 8a9c9a5e5` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/features_surface.py` `ALL 509 FEATURE CHECKS (surface) PASSED`, each rc=0 at the head under `PYTHONPATH=tests/hastub`.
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

