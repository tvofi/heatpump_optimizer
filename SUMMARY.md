STATUS: FINAL

# R12 pre-intake D11 verifier, lens 1 (V1 reproduce)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, a detached worktree per sub-seat. Input: r12pre/find/D11-k1 (10 findings), -k2 (29), -k3 (33) = 72.
Lens 1 = verifier.md steps 1 and 3 plus the perturbation: re-run each harness as stated, apply the stated perturbation, re-run, revert and re-read; run the null control; attack the method.

## Result: 72 confirm, 0 refute, 0 void. Security/privacy findings dropped: 0.

## Notes for the V2/V3 lenses and the judge (method, not verdicts)
- Every baseline matched the finder's number; every metric is a count or exit status, so contention (load1 0.95-7.3, nine sub-seats in parallel) cannot move it. thread_factor 1.00 or n/a.
- k2-7 / k2-10 describe one mechanism (merges while main-protect-checks was unmet); live ruleset 23698884 requires `gate` + 1 approval with no bypass actors visible to this token; the ruleset-history endpoint returned 403, so the toggle times were not observed directly.
- k2-9: the path is not live at baseline: ci_priority.json `priority_cancel: false` gates the only production call to has_merge_verdict.
- k2-11: sub-counts (35 tvofi mandate approvals, 12 with no approval at head) not re-derived; provisional.
- k2-13: the three texts disagree (blocking vs note); a contradiction more than an unenforced obligation, so medium fits better than high.
- k2-14: 0007 predates main-protect-checks (created 2026-09-19); likely a stale decision, while CLAUDE.md names the right ruleset; low fits.
- k2-15, k2-22: the harness checks that hand-picked strings are present, and the perturbation deletes one of them; passages read in context are restatements, not pointers. k2-15 has divergence 0, so low per D11.md:77-78. k2-22's judged_pairs.tsv (14 pairs) is absent from the finder branch.
- k2-5: the gap holds (mandate_state checks the posting account, not who wrote the text), but RULINGS.md:26-29 records the owner directing mandate 6893738184's posting; the proposed regex also matches an owner-written "Successor to mandate <id>". Medium fits.
- k2-1..k2-4: scores come from the finder's hand re-implementation of Scorecard (the binary cannot run here); inputs were checked against the live API. k2-1's claim understates tests/entities.py `_forgery_defects`, which does refuse top-level checks/statuses write and write-all.
- k2-6's harness also prints zero_approval_merges=8, the same reading k2-7 carries.
- k2-24: origin/main moved past the baseline; re-run with --ref HEAD (perturbed 120 vs the finder's 116). The same abort is visible in CI push run 49401723395.
- k2-26: seat-identity and fixer-identity are one contradiction, so 3 distinct recurring items. k2-27: 12 of 14 unresolved paths are history narrative; the live cases are 0013 and 0018 (0018's own status line names the condition that #3575 met).
- k1-2: 5 live active rulesets now (toolchain-stable 28726572 and 28726563, created 2026-12-04), so by the finding's rule 4 lack a control, not 2; GitHub enforces them server-side, so medium at most.
- k1-8: whether the hpo-author App is a ruleset bypass actor is unread (bypass_actors hidden from this token); V3 should check it before settling severity.
- k1-4: the finder's full-lane duplicates arm was not re-run (900 s cap). k1-7: 1 of 20 survivors is inside the self-test, so 19 production refusals.
- k3-14: the control gap holds; the merge consequence is overstated (agy_cloud_admin_merge.py:180-181 refuses a non-40-hex head; the receipt path is keyed by head[:8]).
- k3-16: only the instrument-mismatch refusal got a behavioural harness; the other two were measured by self-test survival alone.
- k3-20: with dev/audit/harnesses added to the pathspec, --check reads 15 refused (14 harness-dir lines: the plant plus 13 existing hits); the finder's 16 is an arithmetic slip. The effect is path hygiene in audit harnesses, so medium may fit better.
- k3-21: the gap is latent (no dev/audit/harnesses file declares live-header today); widening the glob also executes r10_leaf_solver_closure.py (5 false FAILs, because the marker is matched as a substring).
- k3-22: fold_ledger's check tests only that the detector file exists (deleting it gives 1 MISSING-PATH; gutting it gives 0).
- k3-23: round-11 count reads 51/241 under a broader file list against the finder's 46/232; the harness-dir count matches exactly (141/167).
- k3-24: the damage stays in the seat's own worktree; low-medium.
- k3-18: the finder's "empty grep" hits closures.json, selftest_closures.json and a .md doc, but no workflow step runs any of the three drivers.
- k3-5: the finder planted in judge.md (code-owned, so owner review still applies); COMMON.md is a linted corpus file with no code owner, so a plant there reaches main with no owner review.
- k3-7: a first pass reused a stale .pyc; all arms were re-run with bytecode caching off.
- k3-8: the claim says 15 neutered lines; the finder's evidence and this re-run name 16 (self-test catches 8 of 24, including 109 and 128). High rests on the docstring's "ALL preconditions"; by the letter medium.
- k3-9: own arm, stronger than the finder's: with `gate` (the one required check) red and the receipt naming only `other`, the driver still merges (1/1), since `gate` is in AGGREGATE_CHECKS. Not exercised against GitHub.
- k3-28: the self-test's hermetic caps are deliberate per check_scopes.py:1117, and audit-find Prepare refuses on scopes_rc != 0.
- k3-29: the MOVERS half applies only when orch-checkout is set; the WRAP half always applies.
- k3-30, k3-31: medium at the low end (k3-30's line is advisory; k3-31's error is still caught later by the CI policy_lint job).
- k3-33: stamp.py rule 2 refuses a red main independently, which limits the damage; the web-triage and web-decomp-stage guards were not driven, only shown uncovered by check-wave-script.


| id | verdict | baseline reading | perturbed reading |
|---|---|---|---|
| D11-k1-1 | confirm | RESULT budget_file_raise_refused_by_brg=1; grader_loosening_refused_by_brg=0; grader_edit_ | with '/tests/structure.py @tvofi' appended to .github/CODEOWNERS: RESULT grader_edit_owner |
| D11-k1-2 | confirm | (live GETs of the 3 rulesets saved fresh, fed to G1_3.sh) RESULT baseline_drift=0 detected | ids.add moved above the required_status_checks filter in counts.mjs + 22628467 (less RULES |
| D11-k1-3 | confirm | python3 -I G2_3.py: policy files: 86; unowned: dev/governance/roles/COMMON.md; RESULT unow | line 59 '/dev/governance/roles/COMMON.md' deleted from .github/CODEOWNERS: RESULT unowned_ |
| D11-k1-4 | confirm | G2_2: classes=19 unmutated=[citations, no-gh, sunset]; RESULT classes_with_no_mutant=3. G2 | checkCitations, checkNoGh, checkSunset appended to LOOP_CHECK_NAMES: RESULT classes_with_n |
| D11-k1-5 | confirm | MODE=null: RESULT tmp_paths_selftest_rc=0 ref_privacy_selftest_rc=0 tmp_paths_check_on_pla | MODE=mutant (refusal exit -> return 0): RESULT tmp_paths_selftest_rc=0 ref_privacy_selftes |
| D11-k1-6 | confirm | MODE=null: RESULT merge_pr_selftest_rc=0 'merge_pr self-test: 54 checks, 0 failed' | MODE=mutant (HEAD MOVED guard at :519 made 'true // {...}'): RESULT merge_pr_selftest_rc=0 |
| D11-k1-7 | confirm | G4_1b: RESULT refuse_sites=27 survivors=20 (survivors at 2207 [inside the self-test itself | self-test line added after stamp.py:1075 (check 'rule 4: its verdict raises', textual pin  |
| D11-k1-8 | confirm | G4_2 (app_push.sh:422 replaced by ':'): 'ok   REFUSE: pushing main is not this tool's job' | err assertion added after the mainbr arm (st grep -c 'refusing to push main' $W/mainbr/err |
| D11-k1-9 | confirm | RESULT tools/pr/approve_held_runs.sh die_sites=10 survivors=5; RESULT tools/pr/app_comment | listfail arm added before 'mkcase none' (printf 'not json' > runs.json; run listfail o/r $ |
| D11-k1-10 | confirm | baseline owned(empty) rc=2; mutant owned(empty) rc=0; mutant self-test rc=0; RESULT empty_ | self-test arm added: check('main refuses an empty path list', main(['owned','--codeowners' |
| D11-k2-1 | confirm | RESULT token_perm_cells=86; token_perm_workflows=20; token_perm_penalised_files=2 (codeql. | own real edit in worktree (release.yml top contents: write->read; codeql.yml top drops sec |
| D11-k2-2 | confirm | RESULT code_review_changesets=19; code_review_counted=11; code_review_unapproved=11 (sha:9 | own perturbation on a copy of the saved JSON: two of the 11 no-PR commits given a human-au |
| D11-k2-3 | confirm | RESULT signed_releases_lookback=5; signed_releases_signed=0; signed_releases_assets=5; RES | own perturbation on a copy of releases.json: one release (v10.4.22) given heatpump_optimiz |
| D11-k2-4 | confirm | settings: up_to_date=false, last_push_approval=false, dismiss_stale=false, reviewers=1, st | own edits to a copy of ruleset_23698884.json: require_last_push_approval=true alone -> 5 ( |
| D11-k2-5 | confirm | RESULT fetched=116 prs; owner_account_reviews_citing_mandate=110; distinct_mandates_cited= | --perturb (mandate_grant returns None when body past grammar line matches AGENT_DECLARED): |
| D11-k2-6 | confirm | RESULT merges=116 (merge_commit_sha matches git: 116); seat_postable_logins=2 (['hpo-appro | merge_pr.sh:533 'owner_body "$S" ...' prefixed with ':' in own worktree (diff confirmed):  |
| D11-k2-7 | confirm | RESULT zero_approval_merges=8 prs ['4226','4249','4251','4255','4256','4260','4264','4268' | copy of window JSON with one APPROVED non-author review at #4226's head: RESULT zero_appro |
| D11-k2-8 | confirm | RESULT workflow_attests_asset=0; window_releases=22; assets_with_provenance=0; tags_with_p | own worktree, appended step 'Attest the integration ZIP' (attest-build-provenance, subject |
| D11-k2-9 | confirm | RESULT accepted=3 authors; RESULT non_approver_accepted=2; null_control_blocked_verdict_ac | --perturb: accepted=1, non_approver_accepted=0. Real edit in own worktree (cancel_supersed |
| D11-k2-10 | confirm | RESULT window_merges=116; enum_set_api_minus_subject=0; enum_set_subject_minus_api=0; api_ | --perturb gate:4154: ruleset_met_at_merge=79/116 (unmet_with_substitute=32/37, denominator |
| D11-k2-11 | confirm | RESULT window_merges=116; enum_set_api_minus_subject=0; enum_set_subject_minus_api=0; api_ | on-disk cache copy, #4154's one 'Fix review: merge <head>' comment reshaped to 'blocked <h |
| D11-k2-12 | confirm | RESULT window_merges=116; enum_set_api_minus_subject=0; enum_set_subject_minus_api=0; api_ | --perturb disposition:4154: disposition_line_3394=81/116 |
| D11-k2-13 | confirm | CLUSTER C1-red-check-answer copies_present=3/3 :: steward, drc, fixrev; RESULT duplicated_ | perturb.sh F1 (SKILL.md S8 body -> pointer to defect-root-cause.md 'Enforcement', applied  |
| D11-k2-14 | confirm | CLUSTER C2-approval-review-ruleset copies_present=2/2 :: claude, d0007; RESULT duplicated_ | perturb.sh F2 (0007 sentence naming main-protect -> 'as described in CLAUDE.md'): duplicat |
| D11-k2-15 | confirm | dup_clusters.py --finding F3: RESULT duplicated_mandates=4; diverging_mandates=0; redundan | perturb.sh F3 arm in own worktree: RESULT duplicated_mandates=3; diverging_mandates=0; red |
| D11-k2-16 | confirm | dup_clusters.py --finding F4: RESULT duplicated_mandates=1; diverging_mandates=0; redundan | perturb.sh F4 arm in own worktree: RESULT duplicated_mandates=0; diverging_mandates=0; red |
| D11-k2-17 | confirm | dup_clusters.py --finding F5: RESULT duplicated_mandates=1; diverging_mandates=0; redundan | perturb.sh F5 arm in own worktree: RESULT duplicated_mandates=0; diverging_mandates=0; red |
| D11-k2-18 | confirm | dup_clusters.py --finding F6: RESULT duplicated_mandates=2; diverging_mandates=0; redundan | perturb.sh F6 arm in own worktree: RESULT duplicated_mandates=1; diverging_mandates=0; red |
| D11-k2-19 | confirm | dup_clusters.py --finding F7: RESULT duplicated_mandates=1; diverging_mandates=0; redundan | perturb.sh F7 arm in own worktree: RESULT duplicated_mandates=1; diverging_mandates=0; red |
| D11-k2-20 | confirm | dup_clusters.py --finding F8: RESULT duplicated_mandates=1; diverging_mandates=0; redundan | perturb.sh F8 arm in own worktree: RESULT duplicated_mandates=0; diverging_mandates=0; red |
| D11-k2-21 | confirm | dup_clusters.py --finding F9: RESULT duplicated_mandates=3; diverging_mandates=0; redundan | perturb.sh F9 arm in own worktree: RESULT duplicated_mandates=2; diverging_mandates=0; red |
| D11-k2-22 | confirm | dup_clusters.py --finding F10: RESULT duplicated_mandates=9; diverging_mandates=0; redunda | perturb.sh F10 arm in own worktree: RESULT duplicated_mandates=8; diverging_mandates=0; re |
| D11-k2-23 | confirm | RESULT clusters_checked=7; RESULT duplicated_mandates=7; RESULT diverging_mandates=0; RESU | RULINGS.md 2026-11-13 fold-in entry removed (158 bytes, regex applied): R3 copies_present= |
| D11-k2-24 | confirm | (--ref HEAD=baseline, since origin/main has moved to 8eca9cb) HIT 62a4f29c3d -> #4291 (sub | resolvePrFromCommit stamp-subject guard applied (git diff: policy_lint.mjs +1): RESULT sta |
| D11-k2-25 | confirm | RESULT friction_threshold=3; merged_prs=116; release_windows=23; RESULT keys_over_threshol | FRICTION_THRESHOLD = 2 in policy_lint.mjs (diff 1 line): RESULT keys_over_threshold=23; RE |
| D11-k2-26 | confirm | KEY seat-identity week_prs=4 rca_records=0; fixer-identity 3/0; frugal-routing 3/0; prepr- | dev/audit/rca/zz-probe.md containing 'seat-identity': WITHOUT_RCA fixer-identity / frugal- |
| D11-k2-27 | confirm | RESULT decisions=18; paths_checked_in_force=158; RESULT unresolved_in_force=14; RESULT pro | touch+git add -N .github/workflows/budget-raise-gate-rerun.yml, 0018 line 3 -> 'Status: ac |
| D11-k2-28 | confirm | RESULT items=640; items_live=55; RESULT dead_live=2 (plan:2225 wave-4, :2226 wave-5); RESU | 4 `retired` entries .claude/workflows/wave-{4,5,ux,d11}-groups.json -> dev/archive/rosters |
| D11-k2-29 | confirm | STALE x6 (closeout --orch-root default, R11-PRE-PLAN-RENDER, PC-1113-21 unrouted, merge_pr | closeout.py:916 default "" -> "~/hpo-orch" (diff 1 line): closeout probe LIVE; RESULT prob |
| D11-k3-1 | confirm | UNOWNED dev/governance/roles/COMMON.md; RESULT policy_files=54; RESULT unowned_policy_file | CODEOWNERS.perturbed (diff vs baseline: only line 59 '/dev/governance/roles/COMMON.md' rem |
| D11-k3-2 | confirm | planted judge.md:29, unmutated policy_lint.mjs: 'TOTAL: 3 error(s) across 58 policy file(s | lintFile mutant (returns only checkCitations) on same planted tree: 'TOTAL: 0 error(s) acr |
| D11-k3-3 | confirm | planted judge.md:29, unmutated: 'KNOWN-BAD: 5 of 5 ...', 'TOTAL: 3 error(s) across 58 poli | applyKnownBad mutant (out.push(...group) deleted in the !recorded.has(k) arm) on the same  |
| D11-k3-4 | confirm | unmutated assertAcceptance rc=0 'FIXTURE ok: 97 error(s) hold 285 pins'; replace_drive: 'n | positional run over planted pair (web-fragments.md:11 'gh pr checks', judge.md:29 'gh issu |
| D11-k3-5 | confirm | planted judge.md:29 'gh issue list', ledger untouched: '[no-gh] ... judge.md:29: names `gh | after --record-known-bad: 'recorded 6 entr(ies), 7 occurrence(s) ... +1 -0 ~0  + 1x no-gh/ |
| D11-k3-6 | confirm | gate_missing.py (stubbed vector_at, head hub_solve_writes=None): 'FAIL: not measured on on | gate.py:118 'if d["missing"]:' -> 'if False:' (git diff 1 line): 'PASS: dS +0.0000 NULL, n |
| D11-k3-7 | confirm | fold_refusals.py baseline: round-mismatch refused=1 ('REFUSE: ... JUDGE.json is round 3, n | (run with PYTHONDONTWRITEBYTECODE, see attacks) line 448 neutered: round-mismatch refused= |
| D11-k3-8 | confirm | admin_merge.py baseline: 'receipt Status FAIL: ruleset_disabled=0 merges=0 (REFUSE CI-RECE | line 85 neutered: 'receipt Status FAIL: ruleset_disabled=1 merges=1 (returned)'; line 192: |
| D11-k3-9 | confirm | 'RESULT receipt PASS, required check pr-contract FAILURE on GitHub: ruleset_disabled=1 mer | admin_merge_perturb.py (diff: only 'Checks: pr-contract' -> 'Checks: other'): 'ruleset_dis |
| D11-k3-10 | confirm | REFUSE: PROMPT.md at commit 0000... could not be read ... RESULT rc=1 brief_lines=0; --sel | agy_dispatch_brief.py:192 'if sha and prompt_md is None:' -> 'if False:' (git diff 1 line) |
| D11-k3-11 | confirm | REFUSED: .../s/hook/corpus.txt is missing or empty. RESULT rc=1 marker_cleared=0; --self-t | :117 fail=1 -> ':' (diff 1 line): same REFUSED line, RESULT rc=0 marker_cleared=1. --self- |
| D11-k3-12 | confirm | RESULT comments readable, no verdict (null): cancels=['actions/runs/5/cancel']; comments u | :219 'is not False'->'is True': unreadable arm cancels=['actions/runs/5/cancel'], self-tes |
| D11-k3-13 | confirm | refused '../../../repos/x/y/pulls/1/merge#': workflow must be a file name or numeric id; R | :220 'raise Refuse(' -> 'print(': RESULT dispatch_paths=[... ci.yml/dispatches, '/repos/tv |
| D11-k3-14 | confirm | RESULT fixer (null) -> ['refs/heads/handoff/t', 'refs/heads/handoff-body/t']; reviewer wit | 172 neutered: ci-runner 7-char -> ['refs/heads/probe/ci-7-abcdef1']; 163: reviewer no --pr |
| D11-k3-15 | confirm | check --plant: 'RESULT plant_refused=0 planted_units=0 in a.md' rc=1; --self-test 'text_le | 'rc /= 0 if refused else 1' -> 'rc /= 0' (1-line diff): same RESULT line, rc=0; self-test  |
| D11-k3-16 | confirm | compare: 'HOLDOUT FAIL instrument: the fork was read by 111111111111 and the stamp by 2222 | :1623 instrument check -> 'if False:': 'HOLDOUT PASS' rc=0, self-test '112 checks, 0 faile |
| D11-k3-17 | confirm | 'worktree_gc self-test: 160 checks, 0 failed' (62.9 s wall) | :1051 'if [ "$(unpushed_of "$seat_real/wt")" != 0 ]; then' -> 'if false; then' (1-line dif |
| D11-k3-18 | confirm | roster_sync driver: 4 lines rc=ERR (M4, M7, M8, M20: 'anchor not unique ... (0)'), exit=0; | plant M24 made a no-op (replacement == original line): 'RESULT mutant=M24_size_scan_blind  |
| D11-k3-19 | confirm | 'scorecard self-test: ok (with mutants)' | WINDOW_CANCEL 50->49 (diff confirmed applied): 'scorecard self-test: ok (with mutants)' -- |
| D11-k3-20 | confirm | baseline: 'tmp_paths: 0 refused'; with committed plants in dev/audit/harnesses/agreement_t | dev/audit/harnesses added to grep() pathspec: 14 'REFUSE dev/audit/harnesses/...' lines (p |
| D11-k3-21 | confirm | baseline: 'ALL 112 HARNESS HEADER CHECKS PASSED' rc=0 | d15_bundle_reads.py EXPECTED age_polling_silent_flagged True->False + `live-header` line,  |
| D11-k3-22 | confirm | 'fold_ledger: 0 violation(s)' rc=0 | r10_rca_flush_dispatch.py body replaced by `raise SystemExit(0)` (diff: 1 insertion, 96 de |
| D11-k3-23 | confirm | finder's sweep.py over dev/audit/harnesses (475 files): 'py numeric-importing: 167; pin be | committed plant dev/audit/harnesses/planted.py (numpy SVD timed by process_time, no header |
| D11-k3-24 | confirm | clean tree, `timeout 20 python3 dev/audit/harnesses/r11_comments_ratchet_mutants.py`: 'RES | same harness with mutant_guard armed (3 added lines: arm(["tests/comment_ratchet.py"])), s |
| D11-k3-25 | confirm | r10_hotfix_train_policy_mandate_mutants.py, no selector: '8 mutant(s), 1 not as required'  | selector ZZ_NO_SUCH_MUTANT: '0 mutant(s), 0 not as required' rc=0; misspelt real name 'p6' |
| D11-k3-26 | confirm | BEFORE 'RESULT records=176 no_cause=5 no_state=3 no_countermeasure=1 all_three=169' / 'fol | AFTER (R10-N-log-flood state stripped, R11-N-wrong-law truncated to '# rca', _rca fields b |
| D11-k3-27 | confirm | 'inherited_red self-test: OK'; selftest_wiring --check 'selftest_wiring: 174 self-testing, | Deleted ' or not reproduced(...)' at inherited_red.py:141 (git diff: 1 file changed): 'inh |
| D11-k3-28 | confirm | check_scopes.py --repo . rc=1, 5 'over ledger.max_units 4500' lines: s5 4551, s8 5008 (D5) | --scopes scopes_cap5200.json (diff vs committed: only two max_units 4500->5200): rc=0, 0 F |
| D11-k3-29 | confirm | movers_probe: 'git checkout/switch/reset/pull/merge/rebase/stash/clean/restore rc=2, git s | MOVERS -> {checkout, reset, pull, merge} (git diff 1 line): 'git switch rc=0 ... git rebas |
| D11-k3-30 | confirm | shallow fixture: 'is-shallow: true' / 'shallow clone:  true  <- every scoped command measu | line 91 -> 'shallow=false': 'is-shallow: true' / 'shallow clone:  false'; self-test '24 pa |
| D11-k3-31 | confirm | private clone, origin/main=HEAD. AGENTS.md planted (' M AGENTS.md' only): 'planted AGENTS. | hook copy with AGENTS\.md/dev/audit/README\.md added to POLICY_PREFIXES: AGENTS.md plant - |
| D11-k3-32 | confirm | gen_probe: '.claude/rules/gate-scoping.md rc=0', '.cursor/rules/gate-scoping.mdc rc=2', '. | line 93 -> startswith((".cursor/rules/", ".claude/rules/")): '.claude/rules/gate-scoping.m |
| D11-k3-33 | confirm | 'RESULT agents_after_red_gate=0 calls=["main gate"]' | line 160 -> 'if (false && !gate?.green)' (1-line diff): 'RESULT agents_after_red_gate=3 ca |
