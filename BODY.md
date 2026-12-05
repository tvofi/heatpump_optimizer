Mutation-test debt for `custom_components/heatpump_optimizer/frontend.py` (R11-MUTPIN-frontend). Lands the three pins the mutpin box's `mutation_table.py --drain` measured at 004f30d3f5 (`seats/frontend` of b51b3dafb5), applied with `mutation_table.apply_drained` against this tree (result `changed`; frontend.py is unchanged between 004f30d3f5 and the merge base, `git diff --stat 004f30d3f5 3f27f27d60 -- custom_components/heatpump_optimizer/frontend.py` empty, so every pin re-keyed), and kills the four sites no closure driver killed with four new checks in `tests/frontend.py`, the script that already owns `_register_lovelace_resource`. Kill rate 7/7 sites in scope killed and pinned; 0 equivalent, 0 gap. The survivor register row `frontend.py:_www_dir RETURN_DEL d3737df2` is retired with its pin (`record_survivors`' rule: a row stays only while its anchor is unpinned). Re-measured at the merge base: the seven unpinned sites are the seven the box drew, at the same lines, and no other PR pinned any of them.

The four survivors and what now kills each:

- `_register_lovelace_resource GUARD_OFF 6932e9fb` (`if lovelace is None:` to `if False:`): with Lovelace not yet initialised the run fell through to the INFO telling the user to add the resource by hand. Check: `hass.data` without `lovelace` logs exactly one DEBUG record, the not-initialised note.
- `_register_lovelace_resource BOOLOP 82edf9b6` (` and ` to ` or `): object-style lovelace with no `resources` took the dict branch, `.get` raised AttributeError, and the broad except logged a WARNING. Check: exactly one INFO record, "resources unavailable", no warning.
- `_register_lovelace_resource BOOLOP 38740219` (` and ` to ` or `): the shadow-copy WARNING fired for any unrelated resource and for our own stale entry. Check: an unrelated `/local/some-other-card.js` beside our stale `?v=2.8.0` entry logs no WARNING, and the stale entry is updated in place.
- `async_register_frontend GUARD_OFF 4d947b84` (`if hass.data.get(_FLAG):` to `if False:`): a second config entry registered the static path and the resource again. Check: two calls on one hass give one static-path registration and one created resource.

D12 combination matrix: no `custom_components/` or `www/` line changes, so no production behaviour moves and every golden is untouched by construction; the D12 axes (buffer, secondary heat, mixing valve, DHW, control surface, optional sensors, emitters, zones, cooling) do not reach Lovelace resource registration, so no row is reachable. The axis the new checks enumerate is the Lovelace data shape, each row asserted in `tests/frontend.py`:

| lovelace data | resources | result asserted |
|---|---|---|
| absent | - | one DEBUG, no INFO/WARNING (new) |
| object, storage | absent | one INFO "resources unavailable", no WARNING (new) |
| object, storage | unrelated + own stale | updated in place, no WARNING (new) |
| object, storage | empty, second call | one static path, one resource (new) |
| dict, storage | empty | created (existing) |
| object, yaml | empty | nothing written (existing) |

## Head

23b448ed36be11a5889def2dd5fe404b282f4cbd, merge base 3f27f27d600a4427b574d282377658979ecb700f (= origin/main at 2026-12-05T23:16Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/frontend.py'`, the spec the four survivors' own mutants (`old` = the source line, `new` = `if False:` for both GUARD_OFF sites, ` and ` to ` or ` for the BOOLOPs), at 201727cd67 (the commit adding the checks; the head adds only ledger rows to it):

```
mutant_run: per-mutant timeout 60s = max(60, 3 x max(tests/frontend.py recorded 0s, this host's baseline 0.1s))
SURVIVED NULL
KILLED L79_GUARD_OFF
KILLED L87_BOOLOP
KILLED L135_BOOLOP
KILLED L189_GUARD_OFF
```

and the same spec and command at the merge base 3f27f27d60, without the new checks:

```
SURVIVED NULL
SURVIVED L79_GUARD_OFF
SURVIVED L87_BOOLOP
SURVIVED L135_BOOLOP
SURVIVED L189_GUARD_OFF
```

Each mutant applied alone to a `git archive HEAD` copy fails exactly one check, its own: L79 `absent lovelace data logs only the not-initialised debug note`, L87 `object-style lovelace without resources gets the manual-add INFO, no warning`, L135 `no shadow-copy warning for an unrelated resource or our own stale entry`, L189 `a second config entry registers neither the static path nor the resource again`.

The three drained pins re-proven at the head: `--cmd 'env PYTHONPATH=tests/hastub python3 tests/frontend.py'` prints `SURVIVED NULL`, `KILLED L123_GUARD_OFF`; `--cmd 'env PYTHONPATH=tests/hastub python3 tests/typing_ruler.py'` prints `SURVIVED NULL`, `KILLED L91_GUARD_OFF`, `KILLED L34_RETURN_DEL`.

## Null control

The NULL mutant (no edit) SURVIVED in every run above. The unmutated head passes `tests/frontend.py` (`ALL FRONTEND CHECKS PASSED`), the four new checks among them. The drain's own null control, `frontend.py:25 NULL_COMMENT`, survived every driver (`seats/frontend/drain.log`).

## Figures

- frontend.py unpinned sites, base 7 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/frontend.py'` per LISTED operator, counting `UNPINNED` rows; GUARD_OFF 4 -> 0 (13 listed), BOOLOP 2 -> 0 (3 listed), RETURN_DEL 1 -> 0 (1 listed); no other operator lists a frontend.py site. Null control for the count: the base reading of 7, which a rule missing the sites would read as 0.
- Kill rate: 7 killed / 7 in scope (3 drained, 4 new checks); equivalent 0; gap 0. Sites in scope = the base's UNPINNED frontend.py rows of `--list` over every LISTED operator.
- Survivor rows for frontend.py: `grep -c heatpump_optimizer/frontend.py tests/mutation_survivors.json` reads 1 at base, 0 at head; `ls tests/mutation_ledger/survivor_triage/ | grep -c frontend` reads 0.
- Ledger form: `python3 tests/mutation_table.py --normalize` at the head rewrites nothing (`git status --short` empty after it).
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `tests/frontend.py` `ALL FRONTEND CHECKS PASSED`.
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
