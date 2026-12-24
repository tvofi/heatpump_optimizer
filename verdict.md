Fix review: merge f452357c7f3f660bd2367f16ba45f03e7cc067bb

pending-ci: gate

Batch B, stacked on batch A (324ee832aae8, reviewed at `probe/pre-batch-a-324ee832-local`). This verdict covers the combination only. Each part has its own verdict, and those stand:

| step | brings | its verdict |
|---|---|---|
| df0b99e500 | services-repairs-F 307e469a | `pre-services-repairs-f-307e469a-local` |
| 038f792835 | #4910 875864e0 | `pre-4910-875864e0-local` |
| 05ca869d8f | #4858 2395affa | `pre-4858-2395affa-local` |
| 508aca708b | #4809 f51da01d | `pre-4809-f51da01d-local` |
| f563ce82d0 | #4912 2e6ed20c | `pre-4912-2e6ed20c-local` |
| 35b38ff0c0 | config-validation 3acc44e4 | `pre-config-validation-p4-0c5a4ee2-local`; its merge with batch A read here |
| d35e977337 | m2-p2 274e7467 | `pre-m2-p2-274e7467-local`; brings exactly its three test files |
| f452357c7f | #4910's later head e8f3eaaa | no file changes |

I read every hunk resolved by hand with `git show --remerge-diff`, and every commit of the batch's own. The head merges with main 2b1b3b2912 without a conflict. No version, manifest or golden file is touched.

## The hand resolutions

- **services-repairs-F, #4910, #4912**: the notice helper keeps the entry id and `cop_degradation_no_cost`; the entity lists keep the `_entities` rule of the factory reset; the refused undo keeps its test; appended test sections are all there. Right.
- **#4809**: two parts corrected the same limit, one at the bucket's floor temperature and one at the pump's outlet. The merge converts each sample once when it is stored and prices it once when it is read, so nothing is corrected twice. My probe, a pump sampled at full power and then planned for:

| | cases | result |
|---|---|---|
| healthy pump | 96 | no limit in 96 |
| pump giving 80 % of its heat | 96 | limit 0.800 of nameplate in 96 |

  One zone, a combi tank and two zones with a combi tank; no valve and the three valve modes, with a 500 l tank; charge offset 0 and 5 K; four pairs of tank temperatures, among them sampled at 50 and planned at 30 degrees and the reverse. Read at f563ce82d0; the two functions are unchanged since.
- **config-validation with batch A**: `_freq_mode` takes the shared `mode_in_force`, and `_observe_frequency` keeps its new argument. Every line that part adds is in the merged tree, except budget figures measured again, and no line it removed came back.
- **config-validation with batch B, four conflicts**: `_entity_price` goes, and nothing calls it. In `handle_assign_entity` the refusal of a shared entity and the identity check both stay. Both run before anything is written, so a refusal by either leaves every entry as it was. The two test tables hold the rows of both sides. The line count of `tests/features.py` is the merged file's.

## The three points asked for

1. **The import in `quiet_windows.py`** (90c98114). A true, small improvement: one import at the top instead of two inside functions. No cycle: `silent_mode` imports `const`, `dhw_schedule`, `entry_config`, `thermal_model` and `drift`, none of which imports `quiet_windows`, and `structure.py` counts 0 modules in an import cycle. No new load cost either, since `freq_control` beside it already imports `thermal_model`. But the reason given is a fault in the rule: with the old imports put back on this head, `structure.py` calls `silent_mode.level_floor_kw` dead (`dead_top_level_symbols` 1 > 0), although `compose` imports it inside the function and calls it. The walk takes a name imported inside a function for a local of that function and draws no edge to what it names. Any function used only that way is reported dead. The error is on the strict side, so it hides nothing, and it does not block. The rule should follow an import inside a function. I could not compare with main's own rule, which refuses this tree over its seam map.
   Carry: R12-SEAM-structure-counters-F
2. **`inherited_excess_loc` 891**: main has no such row, nor `dead_class_constants` and `dead_nested_functions`. All three come new with #4858, so no recorded budget rises. Every row main has is equal or lower here.
3. **D5 audit scopes**, cap 4500 text units: s4 4486 and s7 4472 at 8cb205e9d2, and all pass. The two later commits change only the mutation ledger. s4 has 14 units left, so the next change to its files must cut text or move a file.

## The mutation ledger

- The triage row of the 1e-6 floor in `_capacity_caps` goes because its line is gone. #4809 calls `compute_cop` without that floor, and the triage's own reason holds: the COP law never returns less than 1.0. The mutant no longer exists, so there is nothing left to kill.
- The three re-keyed rows of `compose` name the line as it now stands; the comparison is the same. Their drivers were not run again, by the author or by me.

## Run by me

`tests/structure.py` at this head: passed, and failed as described with the old imports put back. `tools/audit/check_scopes.py` at f563ce82d0 and 8cb205e9d2: passed. The probe above.

## Notes, not blocking

- The help text of Pump duty control says Control leaves the operating mode "unchanged on idle steps". With #4914 in batch A it writes the hot-water mode on an idle step while space heating is blocked and the house has a tank (#4458). The behaviour is right and the sentence is too broad.
  Carry: R12-TEXT-product-strings

## Not run by me

Every feature script, `tests/entities.py`, `tests/class_ratchet.py`, `tests/guard_pins.py`, `tests/doc_claims.py`, the mutants and the gate. The batch's own seat was still running the #4479 census and the sections of `features_surface.py` and `features_model.py` when I wrote this.
