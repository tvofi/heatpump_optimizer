Mutation-test debt for `custom_components/heatpump_optimizer/repairs.py` (R11-MUTPIN-repairs). Kill rate **1/1** sites in scope killed and pinned; **0** equivalent, **0** gap. Sites in scope = the merge base's `UNPINNED` repairs.py rows of `tests/mutation_table.py --list` over every ratcheted operator: 1 BOOLOP (`DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d`, `if entity_id and value is not None:` -> `or`). `repairs.py` is byte-identical between the drain's head 004f30d3f5 and this merge base (`mutation_table.drain_changed` lists it as unchanged), so the site has not moved and no other PR pinned it in between.

- The mutpin box's kill (`seats/repairs` of 831efd8b75) was landed by `mutation_table.apply_drained(<dir>, HEAD, drain_changed(<head>, HEAD))`, which returned `changed` and wrote the row with `killed_by: tests/typing_ruler.py`: the mutant lets `float(value)` take an `Optional`, which the type ruler refuses. That kill is static, not the behaviour, so this PR adds the behaviour's check and rewrites the row's `killed_by` to that check's script, its reason naming both kills. The check lives in `tests/features_surface.py`: `tests/features.py`, whose `_p8_noent` block holds the guard's other arm ("a repair with no entity id writes nothing"), is frozen at its recorded line count (`tests/features_frozen_budgets.json`; `tests/entities.py` refused the first cut placed there, `lines: tests/features.py has 106472 lines, above the 106452`), and `dev/audit/harnesses/features_freeze.py`'s `home` puts a span importing `repairs`, a module in no seam's table, in `surface`.
- New check "a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow": a `DhwSetpointRepairFlow` confirmed on a notice naming `number.dhw_sp` with neither `value` nor `target`, and with both `None`, must call no service and return a `create_entry` result; the same notice with a value is its in-check null control and must write `number.set_value` 55 once, so an empty call list cannot come from a stub that records nothing. Under the mutant `float(None)` raises `TypeError` before the issue is cleared, so the flow never finishes and the notice stays open.
- Why the entity arm cannot carry the pin: with `entity_id` absent the mutant reaches `write_setpoint(hass, "None", ...)`, whose domain `None` has no set-point service, so it returns `False` with no call; the existing no-entity check reads that identically. Only the value arm separates the mutant.
- Register row `tests/mutation_survivors.json` `repairs.py:DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d` (owner R11-MUTPIN-repairs for R11-MUTATION-SURVIVOR-ROUTING): left in the file, which only the nightly ledger push writes (`entities.py`, "the ledger writer may also rewrite the survivor record in place"); `record_survivors` retires a row whose anchor is pinned on its next run.

D12 combination matrix: n/a. The diff is `tests/features_surface.py` and one ledger file; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction. The behaviour pinned is the existing one.

## Head

3c1dca75b93e76ecbb1ecbe98b845ac0f924c3f7, merge base 3deb75ef54 (origin/main 3deb75ef54 at `date -u` 2026-12-07T06:21Z; `git merge-tree --write-tree origin/main HEAD` clean). It is 70d5d55c86 plus a merge of origin/main 3deb75ef54, which resolved a conflict in `tests/features_surface.py`: main added the section `R11-MUTPIN-name-match: the name matcher's guards and bounds` at the same place this branch added `R11-MUTPIN-repairs`; the resolution keeps both sections, main's first, and `git diff origin/main -- tests/features_surface.py` at this head is exactly this branch's 37-line section. The diff against the merge base is unchanged: the same 4 files, 45 insertions. The authored handoff is c6c21090e1; 8529578769 (`record: the delivery row for #4152`) and the bot's 70d5d55c86 (`ci: re-record closures`) change no code a figure reads. The mutation proof's head end, the scope and the structure ratchet are re-taken at 3c1dca75b9; the base end of the proof and the unpinned-site count are from 0718b3c629, where `repairs.py` and the check's absence are as at 3deb75ef54.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "python3 tests/features_surface.py"`, the full driver the pin names, the spec `[{"name": "BOOLOP_e2b4d39d", "file": "custom_components/heatpump_optimizer/repairs.py", "old": "        if entity_id and value is not None:", "new": "        if entity_id or value is not None:"}]`, run in its default git-archive copy at each end:

```
head 3c1dca75b9 (the check; re-taken after the merge):                       merge base 0718b3c629 (no check):
SURVIVED NULL                                                                 SURVIVED NULL
KILLED BOOLOP_e2b4d39d                                                        SURVIVED BOOLOP_e2b4d39d
```

Killed after, alive before. The kill's reason is the one the fix states: the check's failure line under the mutant reads `TypeError: float() argument must be a string or a real number, not 'NoneType'` for both no-value notices (the check prints its readings on failure; `res` is the exception text, not a `create_entry` dict).

## Null control

The NULL mutant SURVIVED both runs above. Unmutated head 3c1dca75b9: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 515 FEATURE CHECKS (surface) PASSED` (505 at c6c21090e1; main's name-match section adds 10), the new check `ok`, its with-a-value row writing once. The drain's null control, `repairs.py:48 NULL_COMMENT`, survived every driver (`seats/repairs/drain.log`).

## Figures

- repairs.py unpinned sites, base 1 -> head 0: `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep -c 'UNPINNED custom_components/heatpump_optimizer/repairs\.py:'; done`: base BOOLOP 1, every other operator 0; head every operator 0. The base reading of 1 is the count's null control.
- Kill rate: 1 killed / 1 in scope; equivalent 0; gap 0.
- Survivor rows: `grep -c heatpump_optimizer/repairs.py tests/mutation_survivors.json` reads 1 at base and head (the row above).
- Scope at 3c1dca75b9: `python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2899 ENTITY CHECKS PASSED`), `tests/features_surface.py` (`ALL 515 FEATURE CHECKS (surface) PASSED`).
- `python3 tests/structure.py` at 3c1dca75b9: `STRUCTURE RATCHET PASSED`.

## Red checks

- `tests / closures` (job 146123480184 at 8529578769, run 47662397944): introduced by this branch, repaired in it by the bot's `ci: re-record closures` (70d5d55c86); `tests / closures` at 70d5d55c86 is green (job 146134927623). Cause: `UNDER-SCOPED: tests/features_surface.py really reads 1 file(s) the committed closure does not list: tests/hastub/homeassistant/components/repairs.py`. c6c21090e1 moved the value-arm check into `tests/features_surface.py` with a top-level `from heatpump_optimizer import repairs`; `repairs.py` imports `homeassistant.components.repairs`, so the script now executes that stub. At the merge base `tests/features_surface.py` contains no `repairs` import and its closure lists `custom_components/heatpump_optimizer/repairs.py` (read as text) but no `tests/hastub/homeassistant/components/repairs.py`. Repair: the autofix's one-line add of that stub to the closure, the same as `./tests/derive_closures.sh --single tests/features_surface.py` on Linux (26 s in that job's recording lane).
  Cheaper detector: `tools/pr/ci_predict.py`'s `under-scoped` arm, which `prepr.sh` step 6d and `body_push.sh` already run (the whole predictor: 4.0 s wall at c6c21090e1), exists and missed it, so the process state is (c), followed and wrong. Two reasons, each measured at c6c21090e1 against the merge base with main's predictor (origin/main f119b8260f): (1) `top_imports` resolves `from custom_components.heatpump_optimizer import repairs` to `custom_components/heatpump_optimizer/{__init__,repairs}.py` but `from heatpump_optimizer import repairs`, the spelling the tests use, to nothing, so the new edge is not seen (28 `tests/*.py` files at origin/main use the alias at top level, 3 the full name); (2) with the import rewritten to the full spelling as the perturbation, `--only under-scoped` still prints `no closures, fast, governance or instrument red predicted`, because `executed_new_imports` drops every reached `tests/hastub/` file on the premise that a script importing the package already lists the stub, which fails when the script first imports a package module that pulls a stub it never loaded. Repairing both adds no measurable standing cost to the 4.0 s run (two in-memory lookups per new edge). Not built here: this seat owes no code change; the countermeasure goes to the root-cause seat with this measurement as its control.
- `tests / nightly-status`: not in `merge_train.py owed-reds`; not answered.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

