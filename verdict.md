Fix review: blocked 4c25f7eebffe11527fd608d6d26e88c55822d411 class-open: requiredContextsDrift skips a token-hidden field only when it is recorded, so policy_lint is red under an admin token; check_reviews admits an approval by an account without write access

First review, full scope. The SHA read is the handoff tip, unmoved at the last read, and it is the head the body names. No pull request was open on it when I looked. pending-ci: gate.

## Blocking

1. **`policy_lint.mjs` goes red for every caller whose token can read `bypass_actors`.** Same session and token: base `TOTAL: 0 error(s)`, exit 0; head `TOTAL: 11 error(s)`, exit 1 (`ev/policy_lint_base.txt`, `ev/policy_lint_head.txt`). All 11 are `bypass_actors` fields of the four newly recorded rulesets, live but absent from the record. `tools/policy/counts.mjs` computes `unread` from recorded keys that are missing live, so it covers only a non-admin token reading a full record. The diff introduces the other direction, a record without the field. The #4612 companion agrees: `baseline_drift=0` on a non-admin view of the live rulesets, `11` on the admin view (`ev/companion_4612_head.txt`), and there `detected_recorded_deleted` falls to 0. Actions' `GITHUB_TOKEN` cannot read the field, so CI will not show this; a local `prepr.sh` run with an admin token will. The body discloses the omission as an admin read owed, but not that the check fails until then. Fix: record the four `bypass_actors` from an admin read, or report a token-hidden field missing from the record as unrecorded and unchecked, with a fixture arm for each direction. Carry: #4612
2. **`check_reviews` counts an approval GitHub would not.** With the ruleset disabled, this function stands in for its review rules. GitHub counts an approving review only from an account with write access; this repository is public, so any account can submit one. The function reads neither `author_association` nor a permission nor an allowlist. Probe at the head (`ev/probe_outsider_approval.py`, the reviewer's instrument): `outsider_association_NONE=ADMITTED`, `outsider_first_time_contributor=ADMITTED`; nulls `null_no_review=REFUSED`, `null_approver_app=ADMITTED`. The approver App's verdict comment and the owner check on code-owned paths still apply, so the gap is the review requirement on a path nobody owns. No self-test arm has an outsider approve. Fix: count only the pinned owner and the approver App (login, id, type), or a reviewer with verified write access, with a refusing arm. Carry: #4645
3. **The same function judges ownership on a `CODEOWNERS` that may be stale.** It reads `origin/main:.github/CODEOWNERS` from the local ref, and the driver never fetches main; `merge_train.py classify` fetches it only when the ref is missing (`_claimnotes_only_dirty`). A path main has since put under an owner can therefore merge without the owner's approval. Established by reading, not by a run. Fix: fetch main first and refuse if that fails. Carry: #4645

## Reproduced

- Self-tests at the head: agy_cloud_admin_merge 60, proof_watch 56, budget_raise_gate 320, codeowners_gap 59 probes and 20 nulls; 0 failed.
- Mutation: `r12_4645_deadctl.py` 31 live, 0 dead; `r12_4595_codeowners_mutants.py` 13/13; my six mutants of proof_watch, budget_raise_gate and counts.mjs each fail their named check, and the two unmutated proof_watch and budget_raise_gate runs pass (`ev/hand_mutants.txt`). The counts.mjs pair is judged by its FIXTURE VACUOUS line, since item 1 already makes that exit code 1.
- Finders' harnesses, base to head: G2_3.py and policy_owner_gap.py 1 to 0; mandate_selfgrant.py mandates in force 2 to 0, null 1 at both.
- #4596 companion: admitted 59/59 to 41/59, without an App verdict 18 to 0, refused with one 0 at both.
- #4612 companion on the non-admin view: uncontrolled_rulesets 4 to 0.
- layout guard 0 refusals; field coverage ok; no version, notes, claim or production path touched; merges cleanly with main.

## Not established

- The finder's `admin_merge.py` refuses every arm at both ends because its stub predates `classify` and the App allowlist, so it says nothing about this diff.
- `G1_3.sh` was not run: its fake `gh` has no `/rulesets` listing. The companion, the fixer's instrument, was used instead.
- `tests/harness_headers.py` hit my 110 s limit with no FAIL line and before reaching the new harnesses. Left to CI, as are `tests/entities.py`, `tests/structure.py` and the gate.
- The body's `mutant_run.py` PROOF lines and archscore figure were not re-run.

## Notes

- Note: ruleset-parameter: ruleset 23698884 also sets `require_extra_approval_for_unattributed_changes: true`, which neither `check_reviews` nor the body mentions. Enforce it or state it as residue. Carry: #4645
- Note: live-mandate: as the body says, merging refuses mandate 7761231887 until tvofi posts a replacement. Carry: #4646
