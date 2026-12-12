Fix review: blocked 89f1a265697bd39affb4a3d450699c25a40df84b class-open: axis shipped-language unenumerated (e.g. da.json:comfort_band_contradiction)

bus-nonce: 3f1493a6a6c65e8d7813f060545b4340

## Block

- class-open: axis shipped-language unenumerated (e.g. da.json:comfort_band_contradiction). This is the previous round's block at 2e068d4f, and it is still open. None of the 7 branch-only commits since then touches barrier arm 2. `_sp_bare_templates` in `tests/features_surface.py:3216-3220` at the head still filters `n in ("sv.json", "de.json")`. Its check name is still "no sv or de template is only placeholders". The body claims a sentence "in every shipped language (en, sv, de, da, fi, nb)". Body line 143 also says arm 2 "reads every exceptions message and issue description of `strings.json` and `translations/*.json`". The predicate contradicts that.
  - Perturbation at this head (git archive copy, `PYTHONPATH=tests/hastub`): set `translations/da.json` `issues.comfort_band_contradiction.description` to `"{problem}"`. `tests/features_surface.py` gives rc 0, `ALL 646 FEATURE CHECKS (surface) PASSED` (ev/m_da_surface.log).
  - Null control: the same edit in `sv.json` gives rc 1, `FAIL no sv or de template is only placeholders ... [['sv.json:comfort_band_contradiction']]` (ev/m_sv_surface.log). The unmutated head is green (ev/head_surface.log).
  - Repair, unchanged from the last round: make arm 2 read every translated catalogue, for example every `translations/*.json` except `en.json`, instead of a literal pair. Update the check name and the body's arm 2 description to match, and keep the in-run null control green.

## Findings

- Follow-up: carried unchanged from the earlier verdicts. The base `comfort_band_contradiction` issue texts (`{problem}`) have no producer left. They are kept for issues persisted before the upgrade. Carry: dismissed: unreachable text, no user sees it after the first cycle; removal is a cleanup, not a defect.

## Evidence

- Round 4: a delta round over the reviewed head 2e068d4f103b67825aac8e2896bdbf0c0e917f5e. From this round on, fix-review.md says a re-cut is owed.
  - Head measured: 89f1a265697bd39affb4a3d450699c25a40df84b. It equals the PR head read via REST (ev/pr_head.txt, mergeable_state clean).
  - Merge base dc0facbae7 = origin/main. `git merge-tree --write-tree origin/main <head>` exits 0.
  - Roles are current: the three-dot diff over `dev/governance/roles/` is empty.
- `review_carry.py 2e068d4f 89f1a265` prints FRESH-REVIEW. Its branch-only commits are main merges and closure re-records: 8944040d9, 383bde3af, 41d93093f, 05dfb3b06, 6bde60003, ea271c3ca and 89f1a2656. 383bde3af is not an automatic merge. The production delta comes from main's merged PRs (#4219, #4202 and others), which CI reviews on main. None of these commits addresses the block.
- CI: `merge_train.py classify 89f1a265697bd39affb4a3d450699c25a40df84b --pr 4222` prints `GREEN ... pending: none red: none` (rc 0, ev/classify.log). `tests / replay` is completed/failure, but it is not in the `owed-reds` set (ev/owed_reds.txt), so it is not owed an answer (ev/checks.txt).
- The review stopped at the unresolved prior block. The delta's other content was not re-reviewed beyond this.
- seat_comms heartbeat ran (topic rev-4222).
