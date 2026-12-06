Mutation-test debt for `custom_components/heatpump_optimizer/services.py` (R11-MUTPIN-services). Lands the six pins the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/services` of ad27bdb521), applied with `mutation_table.apply_drained` against this tree (result `changed`: services.py is not among the 29 paths main changed since 004f30d3f5, so every pin re-keyed unchanged), and kills the three sites no closure driver killed with three new checks in `tests/features_surface.py`, the surface seam's script that already drives `handle_set_away`. Kill rate 9/9 sites in scope killed and pinned; 0 equivalent, 0 gap. The survivor register (`tests/mutation_survivors.json`) and `survivor_triage/` hold no services.py row at base or head. Re-measured at the merge base: the nine unpinned sites are the nine the box drew, at the same lines, and no other PR pinned any of them.

The three survivors and what now kills each:

- `_set_away_requires_a_field GUARD_OFF 3a4204ff` (`if "active" not in data and "return_time" not in data:` to `if False:`): an empty `set_away` call passed the schema. Check: `SERVICE_SCHEMA_SET_AWAY({})` raises `vol.Invalid` "at least one of active or return_time", and each field alone passes unchanged.
- `handle_set_away GUARD_OFF f0fb50cb` (`if "active" in call.data:` to `if False:`): `active` was dropped before the coordinator. The existing D10-s1-01 check read only `return_time` from each call. Check: the coordinator receives exactly `{"active": False}`, `{"active": True}`, `{"return_time": None}`, `{"active": True, "return_time": None}` for those four calls.
- `handle_apply_topology BOOLOP 3af62947` (` and ` to ` or `): a call disabling hot water on an entry with no tank volume wrote the default volume. Check: six rows over the call's `dhw` field and where a tank volume is configured (table below).

D12 combination matrix: no `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction. The one axis the new checks reach is DHW (tank volume configured or not), enumerated in the apply_topology check, each row asserted on the single options write:

| call `dhw` | volume in data | volume in options | written volume | written `dhw_enabled` |
|---|---|---|---|---|
| True | no | no | `DEFAULT_DHW_TANK_VOLUME` | True |
| True | no | 150 | 150 | True |
| True | 120 | no | not written | True |
| False | no | no | not written | False |
| False | no | 150 | 150 | False |
| absent (null control) | no | no | not written | not written |

## Head

`a91f96af2ebdcb982b15b84495f4b1fcebdb49be` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

dd4062964605861de7dc2f8d2f9418fbefb383b0, merge base 3f27f27d600a4427b574d282377658979ecb700f (= origin/main at 2026-12-05T23:03Z).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`, the spec the three survivors' own mutants (`old` = the source line, `new` = `if False:` for both GUARD_OFF sites, ` and ` to ` or ` for the BOOLOP), run at the head:

```
mutant_run: per-mutant timeout 109s = max(60, 3 x max(tests/features_surface.py recorded 36s, this host's baseline 26.5s))
SURVIVED NULL
KILLED services.py:184 GUARD_OFF
KILLED services.py:654 GUARD_OFF
KILLED services.py:1077 BOOLOP
```

and the same spec and command at the merge base 3f27f27d60, without the new checks:

```
SURVIVED NULL
SURVIVED services.py:184 GUARD_OFF
SURVIVED services.py:654 GUARD_OFF
SURVIVED services.py:1077 BOOLOP
```

so each kill is the new check's. The six drained pins carry the box's own measurement in their `reason` (`seats/services/drain.log`: each mutant took its driver from rc=0 failed=0 to rc=1).

## Null control

The NULL mutant (no edit) SURVIVED at both ends above. The unmutated head passes `tests/features_surface.py` (`ALL 507 FEATURE CHECKS (surface) PASSED`), the three new checks among them. The drain's own null control, `services.py:124 NULL_COMMENT`, survived every driver (`seats/services/drain.log`).

## Figures

- services.py unpinned sites, base 9 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/services.py' | grep -c UNPINNED` per operator; GUARD_OFF 5 -> 0 (51 listed), RETURN_DEL 3 -> 0 (19 listed), BOOLOP 1 -> 0 (7 listed), CMP_BOUND 0 -> 0 (2 listed); CONST, RAISE_DEL, CLAMP_DROP list no services.py site. The 79 listed equal `mutation_table.inventory()` filtered to the module. Null control for the count: the base reading of 9, which a rule missing the sites would read as 0.
- Kill rate: 9 killed / 9 in scope (6 drained, 3 new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED services.py rows of `--list` over every LISTED operator.
- Survivor rows for services.py: `grep -c heatpump_optimizer/services.py tests/mutation_survivors.json` reads 0; `ls tests/mutation_ledger/survivor_triage/ | grep -c services` reads 0.
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/features_surface.py` `ALL 507 FEATURE CHECKS (surface) PASSED`, each rc=0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `gate`: red because the gate found no completed `CI code` run at a91f96af judged against base `main` (`FAIL run(s) [47581347017] at this head are still being judged; their gate decides`): run 47581347017 was cancelled, so nothing was judged. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47581347017. Carry: dismissed: a cancelled run, not a failure on this branch.
- `tests / coverage-ratchet`: cancelled, not failed, at a91f96af: `CI code` run 47581347017 was cancelled at 2026-12-06T01:07Z by the CI-priority cancel that frees runners for critical-path pull requests; no step of the job failed. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47581347017. Carry: dismissed: a cancelled run, not a failure on this branch.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


