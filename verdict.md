Fix review: merge 9ecadb1852c25da6b06ab7c5cf6a746e781c3259
pending-ci: gate

Group R12-SIMPLIFY-P14, round 1, full review. Own diff read from d802c2075ef75e6b29db94c840bf29dded2b6eac against the P14 rows of `decisions.tsv` at b752a0e0320782eb23d28203509c986b0bee55a6.
The dispatch names no bus-nonce. This is a handoff review, so no CI run was read; the gate, the mutation table and the ledger pins are left to CI.

## What was measured

- RESULT folded rules, the fixer's `r12_simplify_p14_ab.py` re-run (a builder's harness; the group has no finder's harness): repairs 0 of 2124, commanded 0 of 16, price 0 of 144, scenario 0 of 512, live 0 of 64, number 0 of 30, whatif 0 of 399, notrun 0 of 399; same_flow 12 of 441, same_assistant 37 of 441, drift 13 of 100, floor 1 of 10. As the body states.
- RESULT null control, `--base HEAD`: 0 on all 12 rules.
- Every differing row was read. They are a number against its text or a copy within 1e-9, and an integer past a double, which raised OverflowError and now reads as unset or different.
- RESULT heat price, reviewer's own harness: `heat_prices` against the removed rounding, 40000 random price and COP rows with None, NaN, infinity, zero and negatives: 0 differ.
- RESULT golden plans, `tests/env_drift.py --capture ... --all` in both trees: 57 of 57 scenarios, byte-identical files. No claim is owed; the claim files are untouched.
- RESULT D12, `tests/generality_matrix.py` in both trees: 73 vectors, 71 pass, the same two fail (row_006, row_011), logs identical but for the elapsed time.
- RESULT scripts at head and base: features_surface, config_flow_steps, assistant, debug_collect, features_model green in both. entities: the same set of red checks by name in both. features_plan: the same two combi exchange checks red in both. At the head only: features, features_actuation green.
- RESULT mutants, reviewer's own, one edit each: 20 driven, 18 killed, 2 survive (finding 1). The body's named line, the draw floor, is among the killed.
- RESULT structure ratchet passes at the head: class_excess_loc 15447, module_excess_loc 19914, both lower. Architecture score against the base: dS +0.0000 NULL.
- VERSION, the manifest and the notes are untouched.

## No setup is worse

The diff changes no solver, plan input value or plant model. With all 57 plans byte-identical and the D12 ledger equal, bill plus comfort is equal on every row measured. No replay in an independent plant was run; equal plans give it nothing to compare. The body's matrix enumerates the stored settings the rules decide by, and carries the plant axes through the 73 vectors.

## Simple and general

No gate, threshold or per-house branch is added. The one constant, 1e-9 in `same_setting`, is the assistant's old tolerance, now used by the options flow as well. Removed arms, checked at their callers:

- `_scale_stat_value`: its caller passes only kWh, kW and °C, all in the table.
- `_shared_reason` cannot take an empty list: both callers raise only on a non-empty mapping.
- NaN humidity: `_parse_block` admits values through `finite_float` only.
- The debug button: a collection started by the option reloads the entry, but the registry default is read once, so the old default hid the button for good.

Rows left in, judged:

- py1-31: accepted. `config_flow` imports `entry_config`, and `tests/config_flow_steps.py` compares DATA_ONLY for equality with the set derived from the forms.
- py1-12, the code list: accepted. One placeholder serves the page, and in the form error texts only the listed codes print it for a range, so naming every ranged field would put a field into another field's message.
- py3-09, `commanded` keeps three fields: accepted. A check ties it to `COMMAND_SLOTS`; dropping a slot turns it red.

## Findings

1. Note: test-gap: two of my mutants survive. `climate.py` showing the displace in place of the effective displace, and `field_label` ignoring its `flow_type`, so a setup-form error would name the raw key. Not killed by features_surface, config_flow_steps, entities, assistant, features_model, features, features_actuation (and features_plan for the first). The code is right in both places: the key and the path are those of the base. The base's lines have the same gap by reading, as this diff changes no check on them; I did not run the mutants there.
   Carry: dismissed: gap predates this diff and behaviour is unchanged
2. Note: stale-reference: `dev/audit/rounds/round11/D17/s1/h_computed.py` calls `config_flow._same_setting`, which is gone, so it no longer runs on this tree. No test, closure or workflow names it.
   Carry: dismissed: round-11 evidence runs at its own commit
3. Note: conflict: the head does not merge into main at 659aa761a9d8, and neither does its base. This group adds `entity.py` and `tests/structure_budgets.json` to the conflicting files. The claim driver refuses `tests/golden/claimed_drift.txt` at both. The stack must be resolved before CI can run on it.
   Carry: R12-MOVE-M4-OPTIONS-SCHEMA
4. Note: figures not re-derived: 210 of 1331 stored triples (py3-09), 21163 to 21129 production lines, 2457 to 2420 branches, 32 pinned sites. None decides this verdict.
   Carry: dismissed: no decision rests on them
