Fix review: merge da591ca2f02f9cb542bafc4e0ecd398703327813

bus-nonce: c740959733981c674463d7c92bd80508

This is the eighth fix-review verdict on #4067, a later round over the reviewed head 39b8026443 (packet `## Review scope: delta`). Head measured: da591ca2f02f9cb542bafc4e0ecd398703327813, the live head per the REST pulls API (`ev/HEAD.txt`).

## Evidence

- RESULT carry: `review_carry.py 39b8026443 da591ca2f0` printed `FRESH-REVIEW` because a420f1ef8 is not the automatic merge of its parents (`ev/review_carry.txt`). The delta is four merges: f1c73a52f (`ci: merge main`, bot), a420f1ef8, 586073630 and da591ca2f. It adds no branch-authored commit.
- RESULT merge resolutions (`ev/remerge_diffs.txt`, `git show --remerge-diff`). a420f1ef8 resolved one content conflict, in `tests/features_surface.py`. The resolution keeps both sides: the PR's firewood-cost section and main's R11-MUTPIN-narrative section. No check is dropped or altered; only the conflict markers and one blank line differ. The other merges had no hand resolution apart from the drivers' `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved tests/closures.json`.
- RESULT PR's own production diff unchanged: the `-U0` +/- lines of the three-dot diff over `custom_components/` are byte-identical at 39b8026443 (base c9ec8f16b5) and at this head (base d6da72aa8c), 333 lines each (`ev/own_diff_delta.txt`).
- RESULT widening assessed, not applied. Main's delta touches two files the PR also edits. In `custom_components/heatpump_optimizer/optimizer.py`, `_resolved_runs` and the L-BFGS-B memo change (solver internals). In `www/heatpump-optimizer-card.js`, main's card changes come in. Both merged textually clean, and the PR's own hunks are unchanged. The PR's `_planned_fuel_sek`/`fuel_cost` path reads only `_Horizon.fuel_sek_per_kwh` and `external_heat_kw`, which main's change does not touch. So no reviewed code is put at a non-obvious risk CI would not detect, and the scope stays the delta.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (13 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`). The mutation proof and its killing checks are carried from the previous rounds' measurement, because no production line of the PR moved. CI `tests / mutation` is green at this head.
- RESULT harness: `dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head printed `RESULT summary: 0 failed []`, rc 0 (`ev/harness_head.txt`). This is the group's own harness; as earlier rounds recorded, no separate finder's harness exists for this owner-ruling group.
- RESULT kernels: `cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`; each kernel printed `ALL 597 FEATURE CHECKS (surface) PASSED` and `ALL 171 FEATURE CHECKS (PLAN SEAM) PASSED` (`ev/kernels.txt`).
- RESULT claims: `env_drift.py --all <merge-base d6da72aa8c>` (`ev/env_drift.txt`): `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE`, rc 0; the one claim moved and nothing unclaimed moved. The claim file's three-dot diff is the one `coord_all_features` line, unchanged from the reviewed head (`ev/budgets_claims_diff.txt`).
- RESULT structure: `tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure.txt`). The raises against the merge base keep their sizes: `class_excess_loc` 16930 -> 16975 (+45) and `module_excess_loc` 21481 -> 21519 (+38). They are the same sizes as at the reviewed head (16930 -> 16975 and 21483 -> 21521); only the bases moved. The delta adds no production line, so it creates no new raise payment.
- VERSION, the manifest, `RELEASE_NOTES.md` and `card_claimed_drift.txt` have no three-dot diff (`ev/version.txt` is empty).
- `git merge-tree --write-tree origin/main da591ca2f0` against origin/main d6da72aa8c exited 0 (`ev/merge_tree.txt`). The head is 0 commits behind main.
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current (`ev/roles_diff.txt`).
- CI: `merge_train.py classify da591ca2f0 --pr 4067` exited 4 and printed `APPROVAL-OWED da591ca2f02f9cb542bafc4e0ecd398703327813 2 budget raise(s), first tests/structure_budgets.json: class_excess_loc: 16930 -> 16975 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 39b802644327, not this head da591ca2f02f: an approval covers only the commit it was given on` (`ev/classify.txt`). Under the brief, the head is judged as GREEN. The live check runs (`ev/check_runs.txt`) have these reds:
  - `budget-raise-gate` and the aggregate `gate`, both red until the owner's approval at this head.
  - `tests / nightly-status`, which is not in the owed-reds set (`ev/owed_reds.txt`).
  - Every owed check is green: `tests / coverage-ratchet`, `tests / fast (3.14, 1-4/4)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`.
- Previous verdict's findings: its one note (stale-head, paperwork) and one finding (instrument friction) are both dismissed paperwork, and neither is code. The `review_packet.py` head-read 403 recurs this round (below).
- D12: the delta is main-merge resolutions with no new behaviour, so it reaches no new axis. The matrix stands as reviewed at 900316db8982.

## Findings

- Instrument friction, repeated for the fourth round: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`, plus a derived `REFUSE required-red` on `gate`. In the same session, a direct `merge_train.py classify` read the head over REST and printed APPROVAL-OWED (rc 4). Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head
