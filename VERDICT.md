Fix review: blocked c330432a54109459ff6a9d16ee04c03f4b2eda9b golden-stale: tests/golden/config_flow.json stale at the head, find_setting options lack building/buffer_room_temp_entity in both renders; golden.py --only config_flow exits 1

bus-nonce: 6957f47ccc9444a97953d1455ee52d47

## Scope

Round: a later round, scoped to the delta from the reviewed head 40f7fe76bbd2b61dc369df692651a45885a84e5c (fix-review.md step 12; packet `## Review scope: delta`). The delta 40f7fe76..c330432a is two branch-only commits: 199a8391, a merge of origin/main cf026a60 (v10.4.4 stamp plus #4256), and c330432a, a no-ff merge of 199a8391. review_carry reads FRESH-REVIEW only because 199a8391 resolves tests/golden/claimed_drift.txt by hand. Per the brief, the review covers what is not main's: the claim file and the merged tests/golden/config_flow.json. No production delta is the branch's own, so nothing widens.

## Block

- Main's #4256 added the find_setting page, whose `setting` select lists every indexed setting. This branch adds the setting `buffer_room_temp_entity`, so the computed select at the head gains one option, `building/buffer_room_temp_entity`, in both the plain and the seeded render. 199a8391 auto-merged config_flow.json textually and nobody re-recorded it (the brief: "not re-recorded locally"), so the committed fixture still holds main's option list without that entry.
  - `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` in a worktree at c330432a: `DIFF config_flow` on `_seeded.find_setting.setting.config.options` and `find_setting.setting.config.options`, `1 of 1 GOLDEN SCENARIOS CHANGED`, exit=1 (ev/golden_config_flow.txt).
  - Null control: the same command at main's merge base cf026a60 prints `ALL 1 GOLDEN SCENARIOS UNCHANGED`, exit=0 (ev/golden_config_flow.base_cf026a60.txt). The staleness belongs to this merge, not to main.
  - `python3 tests/env_drift.py --all` at the head: `STALE config_flow: 2 leaf/leaves differ from the committed file (exact, float-free)` and `1 COMMITTED FIXTURE(S) ARE STALE`, exit=1 (ev/env_drift_all.txt). The fixture is float-free and compared exactly, so the result does not depend on the environment.
  - Option sets (ev/find_setting_diff.txt): plain render committed 216, computed 217; seeded render committed 241, computed 242. The only computed-only entry is `building/buffer_room_temp_entity` in each, and no entry is committed-only.
- The claim no longer describes the branch's diff. At the head, env_drift's `CLAIMED config_flow` moves 5 leaves: the 3 "present on one side only" plus the two find_setting option lists. The claim text says "every moved leaf (3) is 'present on one side only'" and names only the plant_room field and the seed.
- To clear the block: re-record (`PYTHONPATH=tests/hastub python3 tests/golden.py --record --only config_flow`, float-free, so any machine will do), restate the claim with the find_setting option gained in both renders (5 leaves), then re-run `golden.py --only config_flow` and `env_drift.py --all`.

## Findings

- Note: proof-line-unmeasured: vacuous_probe (proto/vacuous-probe; base cf026a60, body = the live PR body) still prints rule C 2: coordinator.py:4323 and :5579 (ev/vacuous_probe.txt). These are the same two lines, at the same numbers, that the verdict at 40f7fe76 measured: :5579 killed, :4323 a NameError stop. This delta does not touch them. They are not survivors and they are body paperwork. Carry: dismissed: measured at 40f7fe76 by the prior verdict; lines unchanged by this delta

## Evidence

- Fixture delta outside the find_setting page: `git diff cf026a60 c330432a -- tests/golden/config_flow.json` has the same +/- lines as the previously reviewed delta `git diff 8938c1bc22 40f7fe76` (the seed plus two plant_room fields; ev/delta_claim_fixture.diff, ev/prior_fixture.diff). The textual merge kept the branch's 3 leaves intact. What it missed is the cross-feature leaf above.
- Claim-file resolution: 199a8391 keeps main's `claims-for: 10.4.4` header and this branch's config_flow claim, and drops main's R11-OUTSIDE-SETTINGS-FIND line. That matches the driver's `MERGE-CLAIM: refused` instruction "keep the claims that describe THIS branch's diff" (ev/remerge_199a8391.txt). The resolution is right in shape. Its claim text is stale per the Block.
- The other ledgers in that merge were driver-resolved (`LEDGER-MERGE: resolved` for structure_budgets.json and closures.json). The branch's budget delta against the new base is class_excess_loc +1, max_class_loc -5, module_excess_loc +15, the same as against the old base 8938c1bc22. budget-raise-gate is red as the owed owner approval, unchanged.
- VERSION, manifest and RELEASE_NOTES.md: the three-dot diff against cf026a60 is empty (ev/version_check.txt).
- Merge with main: `git merge-tree --write-tree origin/main c330432a` exits 0 at origin/main f5c94d30 (ev/merge_tree.txt).
- Prior verdict's findings: both were Notes (figure-stale, proof-line-stale). This delta neither breaks nor settles them.
- CI: `merge_train.py classify c330432a --pr 4154` polled from 06:13 UTC at 60 s intervals; every read so far is `WAIT ... pending: gate red: none` (ev/classify.txt). Live check runs at 06:22 UTC (ev/check_runs.txt): tests / fast shards 1, 3 and 4 still in progress, 2/4 success; tests / mutation, typing and validate-hacs success. `owed-reds` prints tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs. No owed red at this read. I expect the tests / fast shard that runs the config_flow golden to go red on the Block above.
- Not run: `golden.py` under /opt/hpo/venv-ha (no scipy, no paho). The hastub run above is the one the fixture's own re-record instruction names.
