Fix review: merge b847a99ac23173b482815009779a281103141950

pending-ci: gate

Delta review of PR #4845: 886198c5464a03db229c35125645f9efb13f5865, the head the previous verdict names, to b847a99ac23173b482815009779a281103141950. The delta is one commit, a merge of origin/main 5edddfc24fb7260b968a935ad02e100433a4824a.

## The resolution

- By `git show --remerge-diff`, only tests/features_inputs.py and tests/features_model.py differ from git's own resolution with the ledger merge driver. Both hunks hold the PR's sections, then main's; the edits are removed conflict markers, blank lines and one closing bracket.
- The PR's own added and removed lines are the same before and after the merge in all 84 files, apart from two blank lines in tests/features_model.py and the two re-derived budget values below.
- Check calls, base / PR / main / head: features_inputs 174/184/182/192, features_model 309/314/323/328, features.py 5906/5906/5905/5905, entities.py 2233/2233/2252/2252. Each head count is both sides' changes added to the base.
- strings.json and the six translations equal a key-by-key three-way merge.
- Budgets: none is above both parents. class_excess_loc 16321 (parents 16357, 16326), module_excess_loc 21465 (21500, 21469). tests/closures.json: every list equals the union of both parents.
- Production: coordinator.py and entry_config.py were edited by both sides, on separate lines. Main adds no caller of a signature the PR changed. No behaviour of either side is lost.
- VERSION, manifest.json, RELEASE_NOTES.md and tests/golden: no change against main.

## Evidence

RESULT suites at head: features_dhw 34/34, features_model 353/353, features_inputs 192/192; structure, class_ratchet, doc_claims, harness_headers rc=0; entities rc=0.
RESULT ev/mut_merged.txt: 7 mutants over #4669, #4587, #4647, #4434 and #4670, all killed by the merged test files; 3 comment-only controls green.
RESULT ci_predict against 5edddfc24fb7: no closures, fast, governance or instrument red predicted (it does not see a data-file read). env_drift --claims-only: "claims hygiene: origin/main ok".
RESULT merge-tree against origin/main 0bd38e01a5251f362eaae2743c6cb3df727f6787: clean. The live PR head 24a62a5fe6aa93eb293ffffbe083e2474261df0b is an ancestor, so the push fast-forwards.
RESULT finder harnesses: not re-run; the PR's production diff is unchanged by the merge.

## Carry destinations

The body's three carries, checked:
- #4670 residue: its release by two overdraws is in the code and a check drives it, green at this head. Carry: dismissed: released by two overdraws
- class_ratchet red on main: the script exits 0 here. Carry: dismissed: repaired on main
- Ported harnesses. Carry: dismissed: disclosure only, nothing owed

## Notes

- Note: b847a99ac23173b482815009779a281103141950 has no check run yet; the reds on the live head 24a62a5fe6 predate it and the body answers them. Carry: dismissed: the pending gate decides this
- Note: ev/mut_merged.py is the reviewer's, not the finder's. Carry: dismissed: disclosure only, nothing owed
