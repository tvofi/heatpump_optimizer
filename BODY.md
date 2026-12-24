The landing condition is met. This pull request was to land only after a new mandate that its own rule accepts was in force on the tracking issue. Mandate 7995383668 (scope all, from 2026-12-23T13:25Z until 2027-01-15T06:14Z, a comment on #3394) is in force, written in the canonical form this pull request's rule requires; it superseded 7761231887. `budget_raise_gate.mandate_state` at `c9c44ad65f`, unchanged by the merge of main since, run on the live comment and the 1145 comments of #3394, answered `(True, 'mandate 7995383668 (scope all, from 2026-12-23T13:25Z until 2027-01-15T06:14Z)')`; the same run on 7761231887 answered `(False, "mandate 7761231887's body declares an agent posted it, and only the owner grants a mandate")`.

Round 12 group `R12-GOV-merge-integrity`: enforces the ruleset review rules and approver-App verdict comment on `tools/audit/seat/agy_cloud_admin_merge.py` (integrated onto `#4824`'s `classify_ciproxy_merge`), owns `dev/governance/roles/COMMON.md` and the workflow-executed budget graders (`tests/structure.py`, `tests/cycle_lane.py`) with rule H's bounded residue, monitors all 5 live repository rulesets in `tools/policy/counts.mjs` + `tools/policy/fixtures/required-contexts.json`, and refuses mandate grants whose body past line 1 matches `AGENT_DECLARED`.

- Closes #4595.
- Closes #4596.
- Closes #4612.
- Closes #4646.

Additional issues in this group: `#4645` (code halves `D11-k3-8`, `D11-k3-9`, and in-driver `D11-k2-7` addressed here; config/lane halves remain open on `#4645`), `#4597` (`pending owner confirmation`), and `#4546` (`pending owner confirmation`).

Policy and code-owned paths touched (owner approving review required at merge): `.github/CODEOWNERS`, `tools/policy/budget_raise_gate.py`, `tools/policy/counts.mjs`, `tools/policy/field_coverage.mjs`, `tools/policy/fixtures/required-contexts.json`, `tools/policy/policy_lint.mjs`.

Integration note on `#4824`: `origin/main` at `a8912b46825f` already replaced `check_gh_ci_coverage` in `agy_cloud_admin_merge.py` with `merge_train.py classify --stage merge --ciproxy-lane --json`, where `head_ready.decide` evaluates `introduced` before waiving `pending` checks under a `ciproxy` pass receipt. The `#4645` and `#4596` prework changes were layered directly onto that design (`check_reviews`, `verify_app_verdict`, `proof_watch.newest_app_verdict`, and dead-control coverage for every `raise SystemExit(` line above `run_self_test`).

### Repair of the first review's block

The verdict is `verdict.md` on `probe/pre-merge-integrity-4c25f7ee` (`Fix review: blocked 4c25f7ee... class-open`).

1. **A token-hidden ruleset field gave a different answer per token.** `bypass_actors` is served to admin tokens only. `required-contexts.json` now declares each ruleset that omits it, in `ruleset_unrecorded`. A declared field prints one `UNCHECKED` line under every token and is no finding. A field neither recorded nor declared is an error under every token, so CI's token now refuses what an admin run refuses. The class is the field's state in the record (recorded, declared, neither) crossed with the live read (carried, omitted): all six cells have a fixture arm in `policy_lint.mjs`. A declaration naming a recorded field, a field every token reads, an unrecorded ruleset, or a non-list is refused, so it silences nothing else.
2. **An approval GitHub would not count was counted.** `check_reviews` counts only the pinned owner (login, id, type; since narrowed by the second repair) and the approver App (login, id, type, read off `app_approve.sh` through `proof_watch.is_approver_app`, the filter the verdict comment already used). Rejected alternative: asking GitHub for the reviewer's permission, which adds an API answer to trust and admits accounts this repository does not approve with. An outsider's change request still refuses, which is stricter than GitHub, by choice.
3. **`CODEOWNERS` was read off a possibly stale `origin/main`.** `fetch_main` moves `refs/remotes/origin/main` to GitHub's tip, or refuses, before any reader. The class is every reader of `origin/main` in the driver: `review_carry.py`, `merge_train.py classify` and `check_reviews`. The self-test asserts the fetch precedes all three. Main can still move between the fetch and the merge call; that window is the driver's own run time.
4. **Note, ruleset parameter.** `require_extra_approval_for_unattributed_changes` is residue: the driver does not enforce it, and its docstring and instrument page say so. I could not reach GitHub's documentation from this environment to establish what GitHub counts as unattributed, so no predicate was guessed. The other review parameters of ruleset 23698884, read live: one approval and code-owner review are enforced; stale-review dismissal, last-push approval, thread resolution and required reviewers are off. Carry: #4645
5. **Note, live mandate.** The hold on the first line is lifted: tvofi posted the replacement, mandate 7995383668, which this head's check accepts. It refuses the superseded `7761231887`. Carry: #4646

**For tvofi to choose:** whether the four omitted `bypass_actors` lists are recorded. Recording them lets the drift check watch them; it also publishes, in a public file, a field GitHub shows to admins only. Until then they print as `UNCHECKED` on every run and a change to one is not detected. An admin read is available, and the values were not copied anywhere. Carry: #4612

### Repair of the second review's block

The verdict is `verdict.md` on `probe/pre-4885-e9339831-local2` (`Fix review: blocked e9339831... class-open`). `check_reviews` counted any `APPROVED` review of the owner's account at the head without reading its text.

`owner_approval` now asks `budget_raise_gate.approval`, imported, for the one reading of that account. An approval an agent declares counts only when it cites one mandate that is in force at the merge and covers the act: `MANDATE_COVERS_POLICY` where a changed path is policy (`outside.py policy_patterns`, imported), `MANDATE_COVERS_CODE_OWNED` elsewhere. The owner's own undeclared approval counts as before. Three consequences:

- `check_reviews` runs last, after preflight and the ruleset read, so only local work separates the mandate's reading from the ruleset write.
- The owner's own reviews and those an agent declares under the same account are two reviewers. An agent's approval no longer hides the owner's `CHANGES_REQUESTED`, on unowned paths too, where the approver App's approval alone would have merged it.
- The dry-run summary carries `owner_approval`, which names the mandate the approval stands on.

Rejected alternative: a second mandate check inside the driver, which would be a second reading of decision 0013. The driver's own part is the API reads through its stubbed runner, as `merge_train.py` `_mandate_read` does. The class is every way an owner-account approval can differ in text, mandate state, scope, path and the owner's earlier review; `r12_4645_review_domain.py` enumerates it, with the answer owed written from each case's construction.

### Merge notes and pending owner decisions

- `#4646` (merge warning, met): the earlier mandate `7761231887` contained `orchestrator`, `mandate` and `seat` past line 1, so `mandate_state` refuses it under this pull request's rule; `@tvofi` has since posted 7995383668, which the rule accepts (`AGENT_DECLARED` matches `mandate` and `seat` inside human-written successor notes, so a future mandate keeps to the canonical form). Undeclared agent posts under the owner account remain inseparable on GitHub's record.
- `#4595` (merge warning): ruling (c) (`H_RESIDUE = ("tests/entities.py", "tests/features.py")`) is quoted from `prework/r12/4595` (routine `r12prework-4595-r2`, 2026-12-19) and is not yet recorded in `dev/programme/RULINGS.md`; approving `.github/CODEOWNERS` confirms it. `dev/governance/decisions/0008-a-seat-identity-distinct-from-the-owner.md:58` still repeats the stale `COMMON.md is not policy` rationale (record left untouched).
- `#4612` (`pending owner confirmation`): `bypass_actors` on `22628467`, `23937752`, `28726563` and `28726572` is declared unrecorded, see the choice above.
- `#4645` (non-code halves on `#4645`): `D11-k2-7` toggle retirement / ruleset bypass actor or receipt required context and `verdict/<pr>`/`probe/ci-*` pusher auth require owner ruling plus GitHub ruleset configuration. `D11-k2-10` out-of-driver manual ruleset toggles require a new post-merge CI detector lane. `tools/ci/selftest_closures.json` does not yet list `agy_cloud_admin_merge.py`'s new imports (`tools/pr/dependabot_merge.py`, `tools/pr/outside.py`, `tools/policy/budget_raise_gate.py`); left to `ci-autofix.md` rather than duplicating.
- `#4597` (`D11-k2-6`, `pending owner confirmation`): `hpo-approver[bot]` shares orchestrator custody with `hpo-author` (decision 0011) and `merge_pr.sh` owner mode posts as `tvofi` under decision 0013's 2026-10-02 mandate ruling; separating principals requires owner key-custody/App configuration or amending decisions 0011/0013, not unilateral removal of owner mode.
- `#4546` (`D14-k1-1`, `pending owner confirmation`): relaxing exact-head approval binding in `budget_raise_gate.py:641`, `merge_train.py:3250,3734,5742`, or `orchestrator_tick.py:1468` (or `agy_cloud_admin_merge.py` `check_reviews`) conflicts with `CLAUDE.md` rule 2 ("at its head") and `merge_train.py` `_policy_move` ("the train does not re-review"); no gate was relaxed.

## Head

`6c85489f0f6a29b28f30d09db3a8a6150b16d582` is one commit on the live head `7958a613ee026c453b87ea9338866057736d02b9`. It changes `dev/audit/harnesses/r12_4645_review_domain.py` alone: the harness builds its two throwaway repositories with `tests/throwaway_git.py`. `origin/main` is not merged again. The paragraphs below describe the earlier heads.

`7958a613ee026c453b87ea9338866057736d02b9` merges the authored code head `cdc8066507ddf1bc33d417e07ff750546c989f4b` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`cdc8066507ddf1bc33d417e07ff750546c989f4b` (merge-base `origin/main` = `c5f7feb5d66f9d74a1dc840311f0cd9e0764348d`, measured `2026-12-24T02:03:44Z`).

It is `c9c44ad65ff945663215ebedaee084a85d8ffc53`, the head reviewed on `probe/pre-4885-c9c44ad6` (`Fix review: merge`), plus two merges of `origin/main`: `3cec39f17e` (main at `9e8d9ab5f8`) and this one, taken because #4870 then landed and GitHub, which has no ledger driver, would have shown `tests/closures.json` conflicting. Outside this section, the first block of `## Figures` and `## Red checks`, "this head" and "the head" mean `c9c44ad65f`, where those figures were taken; its merge-base was `d92805c868dc`.

The first merge had one conflict, in `tools/policy/field_coverage.mjs`: #4900 gave the `pinned tests/structure.py` entry a `pending` reason, and this branch deletes the entry. It is resolved by the deletion, which is what that reason announced. `tests/closures.json` was merged by the ledger driver as a set union in both. `git show --remerge-diff` shows that one hunk for the first merge and nothing for the second. No budget, claim file or version differs from main.

## Mutation proof

This repair's failing tests are `5fbd8072a5`, committed before its code: `agy_cloud_admin_merge.py --self-test` failed `16/93` there and passes `95 checks, 0 failed` at the head. One refusing arm each: an expired mandate (in force when the review was given), a revoked one, a revocation past the thread's first page, a grant an agent posted, a mandate that does not exist, none cited, scope `budget-raise`, scope `code-owned` where a policy path changes, a comment off the record issues, an older commit, an unreadable mandate, an unreadable thread, and the owner's `CHANGES_REQUESTED` on a code-owned and on an unowned path.

```text
PROOF tools/audit/seat/agy_cloud_admin_merge.py:213 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/agy_cloud_admin_merge.py:233 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
```

Every mutant `mutant_run.py --list --diff e933983124...HEAD` draws above `run_self_test`, plus 11 by hand (judged at the review instead of the merge; policy scope never asked, always asked; a `budget-raise` scope accepted; the reported predicate restored; agent and owner read as one reviewer; the thread read one page deep; owner not needed on an owned path; App approval on another head; anyone counted; the reviews read before preflight): 42 of 42 killed by the self-test, the unmutated copy green. A first pass left four survivors: a record-issue check `mandate_state` already makes, deleted, and the thread's query separator, now asserted.

The first repair's failing tests are `7d03cf6045`, committed before its code:
- `agy_cloud_admin_merge.py --self-test` failed `10/71` there; passes `71 checks, 0 failed` at `e933983124f4`.
- `policy_lint.mjs` failed there with `FIXTURE VACUOUS: a record omitting bypass_actors undeclared produced 0 finding(s)` and, on an admin token, `TOTAL: 11 error(s)`; passes `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 97 error(s) hold 296 pins` at the head.

The first head's failing tests (`ca0201677b`, `969e6ebb4a`, `67c904dddf`), as measured then:
- `proof_watch.py --self-test` failed with `NameError: name 'newest_app_verdict' is not defined` before the fix; passes `56 checks, 0 failed` after.
- `agy_cloud_admin_merge.py --self-test` failed `21/60` (all `#4596` App-verdict arms and `#4645` review/code-owner arms merged); passes `60 checks, 0 failed` after.
- `budget_raise_gate.py --self-test` failed `7/320` (all 7 `AGENT_DECLARED` tokens accepted past line 1); passes `320 checks, 0 failed` after.
- `policy_lint.mjs` failed `FIXTURE VACUOUS: a live ruleset absent from ruleset_objects produced 0 finding(s), 1 required` before the fix; passes `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes` after.

`mutant_run.py --probe --diff origin/main...HEAD` proofs, taken for the first repair at `e933983124f4`, whose line numbers they carry:

```text
PROOF tools/audit/seat/agy_cloud_admin_merge.py:88 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/agy_cloud_admin_merge.py:94 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/agy_cloud_admin_merge.py:184 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/agy_cloud_admin_merge.py:272 CALL_DEL: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/proof_watch.py:106 RETURN_DEL: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/proof_watch.py:311 GUARD_OFF: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
```

At `e933983124f4`, every mutant `mutant_run.py --list` draws in `agy_cloud_admin_merge.py` above `run_self_test`: 80 drawn, 80 killed by its self-test.

By hand, each in its own worktree, the unmutated runs green:
- `counts.mjs`, killed by `policy_lint.mjs`, 7 of 7: the undeclared-field error off; a declared field still compared; each of the four declaration faults off; the `UNCHECKED` line unprinted. The unknown-ruleset and non-list faults die by a crash of the lint, the others by their named fixture arm.
- `agy_cloud_admin_merge.py`, 6 of 6: no fetch; the fetch after the carry and classify; a refspec that leaves `origin/main` alone; owner not counted; App not counted; anyone counted.
- `proof_watch.py` `is_approver_app`, 3 of 3: login, id and type each unchecked. The login one survived at first, and an arm was added.

`budget_raise_gate.py` is unchanged since the first review; its two proofs (`:485 CONST_SWAP`, `:486 GUARD_OFF`) are on #4885's earlier body.

Dead-control enumerator (`python3 -I dev/audit/harnesses/r12_4645_deadctl.py`):
At `e933983124f4` (this head's reading is in `## Figures`):
- `RESULT refusal_lines=32`
- `RESULT dead=0`
- `RESULT live=32`

Hand mutants for `#4595` (`python3 -I dev/audit/harnesses/r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>`):
- `RESULT unmutated=PASS`
- `RESULT mutants_killed=13/13` (M1-M13 all killed).

## Null control

- This repair: five admitted arms in the self-test pass before and after it: the owner's own undeclared approval, the same after their own change request, the same after an agent's change request, an approval under a mandate in force, and one under a `code-owned` mandate on a code-owned path that is not policy. The reviewer's probe keeps `null_owner_plain` and `null_mandate_all` `ADMITTED` at both ends, and the domain harness reads `mandate_refused_owed=0` at both ends.
- Repair, approvals: `r12_4645_review_domain.py` reads `refused_counted=0` (no pinned approval at the head is refused) and `unowned_path=ADMITTED` at both ends; the reviewer's probe keeps `null_no_review=REFUSED` and `null_approver_app=ADMITTED` at both ends.
- Repair, stale main: `current_main=REFUSED` at both ends, so the harness's staleness is what separates them.
- Repair, hidden field: `r12_4612_ruleset_drift.py` reads `baseline_drift_hidden=0` at both ends, and `null_detected_23698884_change=1` at both ends.
- `#4596`: `r12_4596_admin_merge_verdict.py` keeps `refused_with_app_verdict=0/59` at both `a8912b46825f` and `4c25f7eebffe`, while a later non-App `Fix review: blocked` comment is ignored in `agy_cloud_admin_merge.py --self-test`.
- `#4595`: `codeowners_gap.py --self-test` reports `59 probe(s), 20 null(s), 0 wrong` (including non-derived and owner-held residue nulls); `policy_owner_gap.py` and `G2_3.py` drop `unowned_policy_files` from `1` (`dev/governance/roles/COMMON.md`) to `0` while keeping all other files unchanged.
- `#4612`: `r12_4612_ruleset_drift.py` reads `baseline_drift=0` and `null_detected_23698884_change=1` at both ends, and `policy_lint.mjs` asserts `0` findings when live and recorded multi-ruleset objects match.
- `#4646`: a plain single-line mandate (and a mandate with benign human text past line 1) stays `ok=True` in both base and head (`budget_raise_gate.py --self-test` and raw-mandate replay).

## Figures

The merge with main, measured at `cdc8066507`:
- `node tools/policy/field_coverage.mjs --only registry`: `dead=0`, exit 0. Main's copy of that file run over this tree, as CI grades it: `dead=0`, exit 0, with the entry printed `pending`. `--self-test`: ok.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 299 pins`.
- Self-tests: `agy_cloud_admin_merge.py` 95 checks, `proof_watch.py` 56, `budget_raise_gate.py` 320, `codeowners_gap.py` 59 probes and 20 nulls, 0 failed. `codeowners_gap.py --check`: `uncovered_files=0`.
- `r12_4645_deadctl.py`: `refusal_lines=33 dead=0 live=33`. `r12_4645_review_domain.py --tree .`: `mandate_corpus=5400 mandate_admitted_unowed=0 mandate_refused_owed=0 admitted_uncounted=0 refused_counted=0 stale_main=REFUSED unowned_path=ADMITTED`.
- `tests/closure.py select` names four scripts: `tests/entities.py` `ALL 3291 ENTITY CHECKS PASSED`, `tests/doc_claims.py` `ALL 478 checks PASSED`, `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `tests/class_ratchet.py` `classes=23 controls_run=20 void=2 failed=0`. `tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget raised. `tests/closure.py selftest`: 137 pins passed.
- `score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`. `ci_predict.py`: no closures, fast, governance or instrument red predicted. `tmp_paths.py --check`, `ref_privacy.py --check`, `layout.py --guard`: 0 refused.
- Not re-run on the merged tree: the mutation proofs, the #4595, #4596 and #4612 companions. Main changed none of the files they mutate or drive except `policy_lint.mjs` and `field_coverage.mjs`.

The second repair, before = `e933983124f4`, after = `c9c44ad65f`:
- `python3 -I dev/audit/harnesses/r12_4645_review_domain.py --tree <T>` (extended here): `mandate_corpus=5400` cases at both, `mandate_admitted_unowed` 3296 to 0; its earlier metrics are unmoved (`admitted_uncounted=0`, `refused_counted=0`, `stale_main=REFUSED`, `unowned_path=ADMITTED`).
- The second reviewer's `python3 <export>/ev/review_probe.py <T>` (from `probe/pre-4885-e9339831-local2`, sha1 `3bf6f5aa47d7ac2e294189fe8aea476ff2ac92d9`), the driver's column: `expired`, `revoked`, `agent_posted_grant`, `no_such_mandate`, `agent_no_citation`, `owner_changes_then_mandated`, `scope_code_owned` and `scope_budget_raise` ADMITTED to REFUSED. Its raise gate still admits `scope_budget_raise`, because a raise is the act that scope names.
- `python3 -I dev/audit/harnesses/r12_4645_deadctl.py`: `refusal_lines=33 dead=0 live=33`.
- `tests/closure.py select` names four scripts: `tests/entities.py` `ALL 3259 ENTITY CHECKS PASSED`, `tests/doc_claims.py` `ALL 478 checks PASSED`, `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `tests/class_ratchet.py` `classes=18 controls_run=15 void=2 failed=0`. All four ran at `c9c44ad65f`, as did every figure of this block.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget raised. `python3 -I tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`. `ci_predict.py`: no closures, fast, governance or instrument red predicted.
- `prepr.sh` ran scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`): its code-keyed steps were skipped and are CI's.

The first repair, before = `20a66ae26838`, after = `e933983124f4`:
- `python3 -I dev/audit/harnesses/r12_4645_review_domain.py --tree <T>` (new here): `corpus=10500` single reviews at both; `admitted_uncounted` 690 to 0; `stale_main` ADMITTED to REFUSED (a real clone one commit behind).
- The reviewer's `probe_outsider_approval.py <T>`: `outsider_association_NONE` and `outsider_first_time_contributor` ADMITTED to REFUSED.
- `python3 -I dev/audit/harnesses/r12_4612_ruleset_drift.py --rulesets-dir <dir> --tree <T>`: on the five live rulesets read with an admin token, `baseline_drift` 11 to 0 and `detected_recorded_deleted` 0 to 1; on the finder's saved captures, `baseline_drift_admin` (new metric, synthetic lists) 12 to 0. `uncontrolled_rulesets=0` at both: it moves other fields than `bypass_actors`, which stays unwatched on the four declared rulesets.
- `node tools/policy/policy_lint.mjs` against live GitHub: admin token, 11 errors to 0, four `UNCHECKED` lines; the same with `bypass_actors` stripped from each ruleset read, as CI's token sees it: 0 errors at the head, five `UNCHECKED` lines.
- `r12_4596_admin_merge_verdict.py`: `admitted=41/59 admitted_without_app_verdict=0/59 refused_with_app_verdict=0/59` at both.
- Self-tests at `e933983124f4`, on files this repair leaves alone: `proof_watch.py` 56 checks, `budget_raise_gate.py` 320, `codeowners_gap.py` 59 probes and 20 nulls, `field_coverage.mjs` ok, 0 failed; `r12_4595_codeowners_mutants.py` `mutants_killed=13/13`; `field_coverage.mjs --only ruleset`: `read=27 ignored=9 blind=0 dead=0 refused=0`.
- `python3 -I tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`. `tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget raised. `layout.py --guard`, `tmp_paths.py --check`, `ref_privacy.py --check`: 0 refused.
- `tests/closure.py select` names four scripts, all run then: `tests/entities.py` `ALL 3259 ENTITY CHECKS PASSED` and `tests/doc_claims.py` `ALL 478 checks PASSED` at `c4880ab719`, whose only difference from this head is one import line in the new harness; `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED` and `tests/class_ratchet.py` `classes=18 controls_run=15 void=2 failed=0` at `e933983124f4`.

The first head's figures, as measured then:

Commits `3ed16138c750` and `4c25f7eebffe` only replaced `Path(__file__).resolve().parents[3]` with `repo_root(__file__)` in the three new harnesses (`r12_4595_codeowners_mutants.py`, `r12_4612_ruleset_drift.py`, `r12_4645_deadctl.py`); `r12_4612_ruleset_drift.py` was re-run at `4c25f7eebffe`:
- `#4596` companion (`python3 -I dev/audit/harnesses/r12_4596_admin_merge_verdict.py --tree <T> --cache <export>/dev/audit/rounds/round12/D11/s2/cache --conformance <export>/dev/audit/rounds/round12/D11/s2/conformance.py`, harness sha1 `5cbc4ef45a54d88c571eab3af2459ecfbc1089e7`, `conformance.py` sha1 `9aea3c46f83b23d68031b69609600d3f4381c803`): base `ref_verdict_at_head=59 admitted=59/59 admitted_without_app_verdict=18/59 refused_with_app_verdict=0/59`; head `ref_verdict_at_head=59 admitted=41/59 admitted_without_app_verdict=0/59 refused_with_app_verdict=0/59`.
- `#4595` (`python3 -I <export>/G2_3.py`, sha1 `e75683561ba137a92e6ecb7f2a49e2c6a057c2d9`): base `policy files: 86, unowned_policy_files=1 (dev/governance/roles/COMMON.md)`; head `policy files: 86, unowned_policy_files=0`.
- `#4595` (`python3 -I <export>/policy_owner_gap.py`, sha1 `a7cd02d89abea5025e713b0839ea59c873d3a11c`): base `policy_files=54, unowned_policy_files=1`; head `policy_files=54, unowned_policy_files=0`.
- `#4595` (`python3 -I dev/audit/harnesses/r12_4595_codeowners_mutants.py <base-CODEOWNERS-copy>`, sha1 `35a6adfc3a47efe2c8d8e3e9444e40c61b58b622`): `unmutated=PASS`, `mutants_killed=13/13` (measured before `repo_root` helper swap).
- `#4612` (`python3 -I dev/audit/harnesses/r12_4612_ruleset_drift.py --rulesets-dir <export>/rulesets_saved`, sha1 `22999ba207f5bd14874d8e3f2a3e0a69c0c1cdb5`, re-run at `4c25f7eebffe`): base `baseline_drift=0 detected_22628467_change=0 detected_23937752_change=0 detected_28726563_change=0 detected_28726572_change=0 detected_unrecorded_added=0 detected_recorded_deleted=0 null_detected_23698884_change=1 uncontrolled_rulesets=4`; head `baseline_drift=0 detected_22628467_change=1 detected_23937752_change=1 detected_28726563_change=1 detected_28726572_change=1 detected_unrecorded_added=1 detected_recorded_deleted=1 null_detected_23698884_change=1 uncontrolled_rulesets=0`.
- `#4645` (`python3 -I dev/audit/harnesses/r12_4645_deadctl.py`, sha1 `887a1119ec6a50551eaa3f27769958a9e38cd110`): `refusal_lines=31 dead=0 live=31` (measured before `repo_root` helper swap).
- `#4646` (raw mandate captures from `origin/r12pre/find/D11-k2`, `mandate_6893738184.json` sha1 `50ab6a7f3ff09f407c4e2ef44a0e669c07c11b7e`, `mandate_7761231887.json` sha1 `9fb074790639b094ec91839d9489716d39d57f8b`, passed to `budget_raise_gate.mandate_state`): base `6893738184=True 7761231887=True null_plain=True`; head `6893738184=False 7761231887=False null_plain=True`.
- `node tools/policy/field_coverage.mjs --only ruleset --ruleset-json <export>/ruleset_23698884.json`: `RESULT read=21 ignored=9 declared_none=0 blind=0 dead=0 refused=0 runs=22`, `FIELD COVERAGE ok`.
- `node tools/policy/field_coverage.mjs --only registry`: `RESULT read=3 ignored=0 declared_none=39 blind=0 dead=0 refused=0`, `FIELD COVERAGE ok`; `--self-test`: `FIELD COVERAGE SELF-TEST ok`.
- `node tools/policy/rules_sync.mjs --check`, `python3 -I tests/layout.py --guard` (`0 refusal(s) against a8912b46825f`), `PYTHONPATH=tests/hastub python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`), `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` (`RESULT classes=14 controls_run=11 void=2 failed=0`), `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (`ALL 476 checks PASSED`), `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` (`ALL 137 closure shrink pins PASSED`).
- `python3 -I tools/audit/archscore/score.py --diff a8912b46825f`: `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub python3 -I tools/pr/ci_predict.py --base a8912b46825f`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --base a8912b4682`: `34 file(s) with a push site, 13 guarded, 1012 line(s) added since a8912b46825f judged, 0 refused`.
- `prepr.sh` code-keyed run (before `repo_root` helper fix, hit 10-min shell timeout after `machinery ratchet`): `ok policy_lint [143s]`, `ok mutants [350s]`, `ok rules_sync [0s]`, `ok fragments [2s]`, `ok hooks [9s]`, `ok codeowners_gap [5s] RESULT uncovered_files=0 count`, `ok machinery ratchet [51s]`.
- `tests/closure.py select --diff a8912b46825f`: `MODE: SCOPED -- 4 script(s) run, 40 scoped out` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`). Note: full local `tests/entities.py` and `tests/harness_headers.py` hit 10-min shell timeout under shared VM CPU load; targeted `_ruleset_reader_fixture` printed `OK ruleset_reader_fixture moved and null-stable`.

## Red checks

- `governance / instrument-self-tests`: job 159146854375 at `7958a613ee`, two red steps with one cause, this change's own. `r12_4645_review_domain.py` called `git init` and `git clone` itself, at lines 190 and 194.
  - Step 112, `throwaway_git.py --check`: refused those two lines. Main at `c9c5b96f4f` and at `9f4fa043ef` reads 0 such lines.
  - Step 136, the pre-check's self-test, 625 passed and 3 failed: `a tree with no raw repository build passes the raw-git check (null control)`, `and the ok line is the check's own, so it ran`, `and the refusal names the file, the line and the helper`. All three drive that same check over a clone of the head, which held the two lines.
  - Repaired by the shared helper. `throwaway_git.py --check` reads 0 at this head. The fixture block of step 136, run alone, gives the same 3 failures at `7958a613ee` and none here. The harness prints the same nine `RESULT` lines before and after.
  - State (b): the rule and its detector exist. The cheaper detector is `python3 -I tests/throwaway_git.py --check`, one read of the tree, which `prepr.sh` step 6f also runs. Why it did not stop this head earlier was not traced.
- `gate`: jobs 159149494637, 159154270840 and 159164852424 at `7958a613ee`. All three say only that run 51496757820 at this head was still being judged. No verdict of their own; state (c), and no cheaper detector, since it is the order of two runs.
- `governance / wave-script`: not raised by this change. UNRECORDED-BARRIER: N-instrument-locator comes from `main` since #4870; #4904 repairs it (on `main` at 7e94959a). Cheaper detector: the same script run locally; no new one proposed.

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It came from `main` (`tests/entities.py`), where it reads fixed since 2026-12-23T20:22Z; this branch's earlier heads carry it. No cheaper detector exists here: the alert is CodeQL's own.
`governance / policy-docs` was red on #4885's earlier heads: CI grades a head with main's copy of `field_coverage.mjs`, which declared `tests/structure.py` while this branch gives that file an owner and so removes it from the derived set. #4900 is now on main and marks the entry `pending`, so main's copy grades this head `dead=0`, exit 0. The cheaper detector is that same command run with the merge base's copy, about 15 s; `ci_predict.py` did not predict the red.

No check has run on this head yet. The full self-test of step 136 was not run here, only its fixture block.

## Forward-carry

n/a: round-12 issues (`#4645`, `#4595`, `#4612`, `#4646`, `#4597`, `#4546`) are on `origin/handoff/audit-r12-roster` rather than `origin/handoff/audit-r11-roster`; owner warnings and unclosed halves are noted above under Merge notes.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`




