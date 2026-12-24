Saving the **Transfer fees and contract** page again put the DSO product's own values back over the user's edits, although the chosen product had not changed. The transfer-fee rules and the fee mode were lost on the save itself; the peak price and the peak hours, edited on the peak-tariff page, were lost on the next save of the fee page. The catalogue now writes only when the product changes (`D17-s1-01`, high).

**This is the same defect as #4440, which `handoff/r12-fix-config-flow-input` at `ea9f52cb1c7e313eb499221595ceb0de757918df` already fixes and closes.** That branch stands on batch B and is not in this base, where the defect still reproduces. `_apply_dso_catalog` and the field's text in seven files are that branch's bytes, so neither landing order conflicts on them. What this one adds is a check over both products, a registry entry and a smaller fee check. If that branch lands first, this can be closed as built there.

Group R12-SEAM-money-tariff-F.

stacked on 18316ac139aae34ba22847e37cf577de8c60dd02 (batch C, `handoff/r12-batch-c`), which contains batch B `ae0c5f19`.

### Findings

- `D17-s1-01`: built.
- `D1-s3-06` and `D1-s3-74`: unbuilt. Neither has a section in the finding texts at `f6b271e8` or `270ae5a7`, so they stay open carries of this group.

### Behaviour

- A new product, or one chosen after None, writes its rules, sets the mode to time-of-use and fills the peak tariff, as before.
- The product already in force writes nothing; what the page submits is saved as typed.
- To write a product's values again: save with None, then choose the product.
- An edit made in the same submit that changes the product is still overwritten by that product, as the field's text says.
- A catalogue row corrected in a later release no longer reaches an install on its next save; the field's text says how to take it.

### Alternatives considered

- Write only the fields that still hold the product's own values: rejected. An edit that happens to equal the old value cannot be told from an untouched field, and the peak fields are not on this page.
- Reset the product to None after writing: rejected. The page would stop showing which product the values came from.
- Compare inside `grid_fee.apply_catalog`: rejected. It answers what a product's fields are; whether the user has just chosen it is the form's knowledge.

### Text

`dso_product` in `strings.json` and the six languages said the product keeps writing its values. It now says that they are written when the product is chosen, that later edits are kept, and how to take a newer row (`D6-s6-13`, `D6-s9-01` and `D6-s11-14` each list the sentence; they stay with their text group). The Swedish DSO tariff row of `docs/configuration.md`, "You can still edit the generated text", is true now and stays as it is; the sibling branch extends it.

### Meets

- `handoff/r12-fix-config-flow-input`: the merge of the two conflicts in `docs/configuration.md` alone. The same conflict exists between that branch and this base without this diff, which does not touch the file.
- fix-nzone-config-flow: this diff's lines in `config_flow.py` are `_apply_dso_catalog` and `_grid_fee_errors`, neither in the zone-group editor. That branch is not published, so the merge is untested.

### Budget

The sibling's function is two lines longer than the old one, and `module_excess_loc` had no headroom. `_grid_fee_errors` now names its currency and tests the fee problem in one step, three lines fewer with the same behaviour. `class_excess_loc` and `module_excess_loc` are recorded lower; nothing is raised.

### Check scopes

`prepr.sh`'s `check scopes` step refuses with "D5 s2 holds 4596 units (max 4500)". That is batch C's own reading: the step prints the same 4596 for the untouched base against `origin/main`, and for this diff against its base every affected seat is within the cap. The move of `tools/release/**` from s2 to s10 at `69b4891c` is already in the base, whose `scopes.json` is newer, so nothing is taken from it and the file is not edited. The batch owes s2 a new split.

### Reds of the base

None of these reads a line this diff changes, bar the one count named below. They are batch C's to repair before it lands.

- `features.py`: the #1523 class check, "stale ['_apply_split']": a disposition whose site no longer needs one. The check alone was run at both ends, with the same line.
- `harness_headers.py`: four, all from `dev/audit/rounds/round4/D6/claims.py`: `docs/architecture.md` does not map `zone_learning.py`.
- `entities.py`: eight. The same missing map row; the unpinned total over its cap (1136 at the base, 1138 here, cap 779: the two new sites are killed and await their pin); two spans in another seam script than their home, which fails the freeze check and its two copy controls; and the unlisted learner seam `_load_scalar_learners`, which fails the N-confounded-learner barrier and its two controls.

### D12 combination matrix

The diff reads two stored keys, the product and the submit's product. No plant option reaches it, so hydronic layout, zones, hot water, wood, solar and pump type are not axes of it.

| Axis | Row | Behaviour | Tested by |
|---|---|---|---|
| product, both catalogue rows | same as stored | 4 edits kept | `config_flow_steps.py`, "a page saved again with the product in force" |
| product, both catalogue rows | changed to None | 4 edits kept | the same check |
| product, both catalogue rows | chosen with none stored, with None stored, after the other product, after a retired id | written | "a newly chosen DSO product writes over the earlier edits" |
| submit | refused first, then corrected | judged against the stored product, not the refused one | both checks submit an unreadable rule first |
| fee mode | live sensor, its entity set | kept or switched with the rest | both checks |
| null control | no product chosen | goldens byte-identical to the merge base | `env_drift.py --all` |

## Head

d95f382e9e3de2686eb40631d891ee41332190d3 (measured against its base `18316ac139aae34ba22847e37cf577de8c60dd02`; `origin/main` stood at `4230235afbe0edc4e69dd97d00a50e8d09b10683` at 2026-12-24T18:03Z and is contained in it)

## Mutation proof

Failing test first: on the unfixed function `config_flow_steps.py` prints `FAIL a page saved again with the product in force, or with none, keeps the user's edits`, naming both products with 0 of 4 edits kept.

- `PROOF custom_components/heatpump_optimizer/config_flow.py:2073 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:2074 RETURN_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:3846 STMT_DEL: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:3847 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit` — `python3 tools/audit/seat/mutant_run.py --probe --diff 18316ac139aae34ba22847e37cf577de8c60dd02...HEAD --cmd 'python3 tests/config_flow_steps.py'`, each of the four mutants the diff draws

The first is the old behaviour: with the guard off, the catalogue writes on every save.

## Null control

- At the base the harness of #4440 loses 6 of 6 edits, and 0 of 6 with the product set to None first. At the head it loses 0 of 6 in both arms, and a first selection still writes for 2 of 2 products.
- The check "a newly chosen DSO product writes over the earlier edits" passes at the base and at the head: the fix does not stop the catalogue from writing.

## Figures

- `RESULT edits_lost=6/6 count` at the base, `RESULT edits_lost=0/6 count` at the head; `null_edits_lost=0/6` and `selection_writes=2/2` at both — `dso_product_reapply.py` and its `_common.py` from `refs/heads/r12pre/find/D17-k1` at `edc7aeaf650a48f122b0e3361e2dfcb8e39401fa` (sha1 `93dcdaf9fa066b7129525225c207fdac992bf203`), laid over each tree. No harness under the id `D17-s1-01` was found on the refs searched (the round-12 D17 finder, verifier, judge and re-verify refs).
- The finding's own metric, of 4 edited fields those overwritten: 4 at the base and 0 at the head for each of the two products; 4 at both ends when the product is new — `config_flow._apply_dso_catalog` driven by hand with the rules, the mode, the peak price and the peak hours edited
- `ALL 1178 checks PASSED` — `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
- `STRUCTURE RATCHET PASSED`; `class_excess_loc` 15622 to 15619, `module_excess_loc` 20251 to 20250 — `PYTHONPATH=tests/hastub python3 tests/structure.py`
- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff 18316ac139aae34ba22847e37cf577de8c60dd02 HEAD`
- Seams of the class, a page's save that writes keys the user did not submit: the `finish` functions and direct rows of `_SAVES`. `_apply_dso_catalog` is closed here. `_combi_preset_fill` and `_room_source_preset_fill` already write only when the chosen kind differs from the stored one. `dhw_windows_save_updates` turns hot water on only for a changed window. `_peak_window_as_int` and `_building_wood_flag` write no value of a preset. `_preset_save` derives while the preset switch is on, and an edit of a derived value turns that switch off (`_disarm_preset_on_derived_edit`). The P2 registry in `tests/entities.py` now holds the one call of `apply_catalog` in production, as `dso_product_write` — `grep -n "_registry_save\|_preset_save\|_thermal_save" custom_components/heatpump_optimizer/config_flow.py`
- Scoped gate, the 25 scripts `python3 tests/closure.py select --diff 18316ac139aae34ba22847e37cf577de8c60dd02` names and the four of `tests/run.sh`'s `run_always` lines it adds, each run at the head with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` and the base as `GOLDEN_REF`, three at a time: 26 exit 0, `env_drift.py --all` among them. Three are red, and each prints the same reds on the untouched base: `features.py` 1 of 6488, `harness_headers.py` 4 of 119, `entities.py` 8 of 3337 (next section)

## Unpinned sites

- `config_flow.py:2073 GUARD_OFF` and `config_flow.py:3847 GUARD_OFF`: both killed by `tests/config_flow_steps.py` (above), pinned by `mutation-autofix`. The pin that named the replaced line of `_grid_fee_errors` is deleted.

## Approval

No approval is recorded here. This diff changes no policy file; `dev/governance/dimensions/D15.md` differs from main only through the stack (#4909), and tvofi's review of that pull request is where it is approved.

## Red checks

- `tests / mutation` at d95f382e9e3d: red by construction on the 617 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
