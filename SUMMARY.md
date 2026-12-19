STATUS: FINAL

# D11 verifier, lens 2 of 3 (V2 independent: verifier.md steps 2 and 4)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees. Input: r12pre/find/D11-k1 (10), -k2 (29), -k3 (33) = 72 findings.
Per finding: the finder harness and perturbation re-run where runnable (both readings quoted), the null control, an independent harness with its own metric definition, and for each control-gap claim a single-line production mutation applied and the control run against it. Eight parallel sub-seats on a 4-core box; load1 is recorded per row and timed numbers taken under contention are marked provisional.

Verdicts recorded: 72 of 72; confirm=72 refute=0 void=0; provisional=0.
Security/privacy findings dropped from this output: 0.

| id | verdict | severity vote | own reading |
|---|---|---|---|
| D11-k1-1 | confirm | same | baseline RESULT unowned_graders=6 (cycle_lane.py, doc_claims.py, entities.py, features.py, harness_headers.py, structure.py); with '/tests/structure.py @tvofi'  |
| D11-k1-2 | confirm | same | baseline: live_rulesets=5 blind_rulesets=4 (22628467, 23937752, and also 28726563/28726572 toolchain-stable-push-restrict / -ff-only, created 2026-12-04, before |
| D11-k1-3 | confirm | same | baseline unowned_named_policy=2: dev/governance/roles/COMMON.md and dev/programme/RULINGS.md (CLAUDE.md states RULINGS.md 'is not policy', so 1 policy file); pe |
| D11-k1-4 | confirm | low | baseline: RESULT unarmed_pinned_classes=5 (citations, no-gh, sunset, plus table and stats, which are naming-convention misses: their functions checkTableSplit / |
| D11-k1-5 | confirm | same | tmp_paths.py: 360 (usage rc 2) and 374 (--check refusal) both survive (self-test rc 0) -> 2/2 production exits uncontrolled. ref_privacy.py: 648, 662, 1512, 152 |
| D11-k1-6 | confirm | same | 519 rc=0 (54 checks, 0 failed) survives; 554 rc=1 (3 failed) killed. 521 and 539 also read rc=0 but my rewriter mangled them (replaced an argument, not the cond |
| D11-k1-7 | confirm | same | baseline: refuse_sites=26 (outside self_test) unreached_refusals=21: 2845, 2888, 2935, 3057, 3063, 3078, 3085, 3088, 3095, 3108, 3110, 3113, 3125, 3129 (rule 4) |
| D11-k1-8 | confirm | low | baseline refuse_arms=18 rc_only_refuse_arms=11 (preprfail, nokey, ghfail, ghunknown, mainbr, usage, bhand, bonlyfix, rbonly, orecarry, ucombo); with the finder' |
| D11-k1-9 | confirm | same | approve_held_runs.sh: failopen_survivors=5 of 10 ([88, 97, 101, 118, 166], the finder's set); with the finder's listfail arm: 4. app_comment.sh: failopen_surviv |
| D11-k1-10 | confirm | same | baseline refusal_returns=3 unreached=3 (:109 empty list, :115 glob refusal in main, :118 usage); with the finder's arm: unreached=2 (:109 now executed). |
| D11-k2-1 | confirm | same | baseline 0 (release.yml -> min via top contents:write plus job contents:write; codeql.yml -1 security-events at top); release top -> contents: read only: 9; plu |
| D11-k2-2 | confirm | same | 19 changesets; 8 PR changesets, all authored by hpo-author[bot] with a non-author APPROVED review, so skipped; 11 no-PR changesets (7 hpo-ledger[bot] 'ci: recor |
| D11-k2-3 | confirm | same | Releases v10.4.22..v10.4.18: one asset each (heatpump_optimizer.zip), immutable=false, 0 signature or provenance assets, so score 0. Attestation for the tar dig |
| D11-k2-4 | confirm | same | live: deletion+non_fast_forward (22628467), and pull_request (1 reviewer, code owner, last_push false, dismiss_stale false) plus required_status_checks (gate, s |
| D11-k2-5 | confirm | same | 111 approvals over 69 PRs (6893738184: 69, 7761231887: 42), both mandates agent_declared=True. Both comments: user tvofi, unedited (created == updated), on #339 |
| D11-k2-6 | confirm | same | Approver logins at head: hpo-approver[bot] on 46 PRs, tvofi on 63, and no other login (0 PRs with an approver outside the seat-postable pair). Of the tvofi head |
| D11-k2-7 | confirm | same | All 8: reviews = [] (no review of any state), merged_by tvofi, author hpo-author[bot]. gate at head: failure or cancelled only on #4226 #4249 #4251 #4256 #4260  |
| D11-k2-8 | confirm | same | 22 window assets, all heatpump_optimizer.zip, 0 attested (every lookup 404). v10.4.22 zip sha256 2971311494a4... verified by download: 404. v10.4.3: job 'releas |
| D11-k2-9 | confirm | same | accepted = [anonymous-user, github-actions[bot], hpo-approver[bot]]: 2 of 2 non-approver posters accepted. The quoted control is rejected. Code: cancel_supersed |
| D11-k2-10 | confirm | same | Enumeration: git log --first-parent --merges --since=2026-12-12T14:15:42Z 20d2f3a9e5 gives 116 'Merge pull request #N' subjects. The REST pulls list (state=clos |
| D11-k2-11 | confirm | same | baseline VHEAD (any login != author) 41/91, VHEAD_APP 41/91; perturbed verdict:4154 -> 40/91. Of the 50 without an App verdict at head, APPROVED at the head by: |
| D11-k2-12 | confirm | same | baseline DISP 82/116; the 34 missing split by head prefix fix 12, record 11 (of 13 record merges), handoff/selftest-absorb 11 (of 11). The 12 fix merges fall be |
| D11-k2-13 | confirm | medium | baseline OWN_DIV k2-13 diverging=1 (blocks: SKILL.md; note_not_block: defect-root-cause.md, fix-review.md), copies=3; perturbed (SKILL.md 'blocked verdict' -> ' |
| D11-k2-14 | confirm | low | baseline diverging=1 (CLAUDE.md: main-protect-checks; 0007: main-protect); perturbed (0007 -> main-protect-checks) diverging=0. Live API: 23698884 main-protect- |
| D11-k2-15 | confirm | low | baseline 15a copies=2, 15b copies=2, 15c copies=3, 15d copies=2 -> 4 duplicated, redundant=5 (same as the finder); perturbed (S1 replaced by a pointer to ci-aut |
| D11-k2-16 | confirm | same | baseline copies=2 facts [7,7]/7; perturbed (tests/README.md lease paragraph replaced by a pointer) copies=1 facts [7,3]/7. |
| D11-k2-17 | confirm | same | baseline copies=2 facts [5,5]/5 (CLAUDE.md, root-cause.md); perturbed (root-cause.md:6-8 -> pointer) copies=1 facts [5,2]/5. |
| D11-k2-18 | confirm | same | baseline 18a copies=2, 18b copies=2 (COMMON.md, dev/audit/README.md); perturbed (README HPO_PLANDATA sentence -> pointer) 18a copies=1 facts [2,0]/2. |
| D11-k2-19 | confirm | same | baseline copies=3 redundant=2 (CLAUDE.md, orchestrator.md, fixer.md); perturbed (fixer.md sentence -> 'Rulings: CLAUDE.md.') copies=2 redundant=1. (My first who |
| D11-k2-20 | confirm | same | baseline files=2 (D11.md, D13.md); proposal-triage.md:15-26 read by hand: it states the 20%/10% bars and no measurement exemption |
| D11-k2-21 | confirm | same | names_stmt files=6 (D4.md, D10.md, D4/D5/D9/D10-criteria); d10brief files=2; d9brief files=2 -> 3/3 keys duplicated. By hand: D4-criteria:3 and D5-criteria:3 us |
| D11-k2-22 | confirm | low | 9/9 keys in >=2 files. Corpus-wide spread is wider than the finder's: 'L or XL ... with no approved design' is in 4 files (adds CLAUDE.md), and '## Raise justif |
| D11-k2-23 | confirm | same | 7/7 keys in exactly 2 files (RULINGS + the named policy file); live entries=98 (125 in the whole file), 30309 bytes (matches). All 7 cited line ranges are above |
| D11-k2-24 | confirm | same | since dc0facba: mode=subject prs=1 why='merge commit 62a4f29 names #4291 in its subject, but that pull request's merge commit differs...'; since 2408386612 (v10 |
| D11-k2-25 | confirm | same | 22 tagged windows (+1 untagged tail = 23); merges per window: 1(x4), 2(x2), 3(x2), 4(x5), 6(x3), 8(x2), 9(x2), 13, 15 -> median 4, so a key needs 3 of about 4 P |
| D11-k2-26 | confirm | same | rca hits: seat-identity 0, fixer-identity 0, prepr-closures 0, frugal-routing 1, but that one is dev/audit/rca/ci-red/stats_v7.1.2.txt, a stats census line ('2  |
| D11-k2-27 | confirm | same | (a) .github/workflows/budget-raise-gate-rerun.yml absent; budget_raise_gate.py:57 says 'rerun-stale retired with budget-raise-gate-rerun.yml'; 5416c02241 2026-1 |
| D11-k2-28 | confirm | same | none of the four exists (all are in dev/archive/rosters/); live=2 (wave-4 and wave-5 at 2225-2226, under '## Documentation discipline' line 2202), record=9. Tot |
| D11-k2-29 | confirm | same | closeout self-test: 'PASS a run without --orch-root refuses (rc 2) naming it', 57 checks 0 failed. merge_pr self-test: 'ok UNSTABLE with every red non-required  |
| D11-k3-1 | confirm | same | baseline: policy_md=56 no_owner=1 (dev/governance/roles/COMMON.md); with finder's perturbed CODEOWNERS: no_owner=0. Live ruleset 23698884 (gh api GET): main-pro |
| D11-k3-2 | confirm | same | unmutated: '[counts] ... verifier.md:10: states 999 ... derived 800', '[no-gh] ... names `gh run`', 'TOTAL: 2 error(s)', FIXTURE ok, rc=1. mutant: 'TOTAL: 0 err |
| D11-k3-3 | confirm | same | unmutated: TOTAL 2, rc=1. 'if (false)' mutant: 'KNOWN-BAD: 7 of 5 recorded defect(s) still present, in NaN recorded occurrence(s)', 'TOTAL: 0 error(s)', 'FIXTUR |
| D11-k3-4 | confirm | same | base rc=0 97 errors; GH_LOSSY never-matching: rc=0 'FIXTURE ok: 96 error(s) hold 285 pins'; GH_RE never-matching: rc=0 'FIXTURE ok: 96 error(s) hold 285 pins';  |
| D11-k3-5 | confirm | same | (a) rc=0 TOTAL 0 with ledger 5->6 entries; (b) budget_raises=0 PASS rc=0; (c) owner None; (d) 0 (governance.yml:118 mentions it only in a comment, saying the le |
| D11-k3-6 | confirm | same | baseline: 1 / 1 / 0 (both missing cases refused); mutant gate.py:118: 0 / 0 / 0 (both PASS 'dS +0.0000 NULL') |
| D11-k3-7 | confirm | same | base rc=0; survivors (rc=0, 0 FAIL lines): 448, 471, 473, 501, 504, 534, 545, 548; killed (rc=1): 451, 457, 466, 468, 489, 564 -- identical partition to the fin |
| D11-k3-8 | confirm | medium | 24 refusal lines; 16 survive with '16 checks, 0 failed' rc=0: 62,79,85,89,98,102,105,132,135,181,189,192,194,196,217,244; 8 killed (6 by a failed check, 2 by a  |
| D11-k3-9 | confirm | same | 'gate' FAILURE with receipt naming only unit-tests: disables=1 merges=1; 'sweep-self' FAILURE, same receipt: 1/1; 'structure' FAILURE with receipt naming struct |
| D11-k3-10 | confirm | same | baseline: subagent rc=1 stdout_lines=0; inspect rc=1 stdout_lines=0. mutant :192: subagent rc=0 stdout_lines=9 unreadable=1; inspect rc=0 stdout_lines=3 |
| D11-k3-11 | confirm | same | baseline: empty rc=1 cleared=0, nohooks rc=1 cleared=0, stale rc=1 cleared=0. :117 neutered -> empty rc=0 cleared=1; :134 -> nohooks rc=0 cleared=1; :147 -> sta |
| D11-k3-12 | confirm | same | baseline: null -> (21, e*40, [77,78]); rc1 -> None; non-JSON -> None; fork -> None. :219 is True -> rc1 and non-JSON both picked (21,...,[77,78]); :212 -> fork  |
| D11-k3-13 | confirm | same | baseline: all four arms REFUSE, null 'ci.yml' WRITE POST .../ci.yml/dispatches. :220 neutered -> 'deploy/x.yml' WRITE POST .../workflows/deploy/x.yml/dispatches |
| D11-k3-14 | confirm | same | baseline: all five invalid arms REFUSE; null 40-hex -> ['refs/heads/probe/ci-9-bbbbbbbb']. :172 neutered -> 39-hex head returns ['refs/heads/probe/ci-9-bbbbbbbb |
| D11-k3-15 | confirm | same | baseline: c.json rc=1 (plant_refused=0 planted_units=0), m.py rc=0 (plant_refused=1 planted_units=1); rowed-plant ledger do_plant=False rc=1 orphan_lines=1, do_ |
| D11-k3-16 | confirm | same | baseline: ABLATE -> REFUSE; unset (null) -> PROCEEDED (scorer invoked); ledger other fork -> REFUSE; compare -> rc=1 HOLDOUT FAIL instrument. :117 env key renam |
| D11-k3-17 | confirm | same | unmutated copy: 'ok OWN17 orphan merged-branch seat with an unpushed commit: kept' (161 checks, 1 failed: only the PR-read count, 'got 8, want 7', which the ext |
| D11-k3-18 | confirm | same | roster_sync driver on the single ERR plant: 'rc=ERR fails=0 ... (0)' 'restored' exit=0 (main() never sets an exit code; ERR path just returns). Deeplink with pa |
| D11-k3-19 | confirm | same | baseline WINDOW_CANCEL=50: edge=1 long=47. 49: edge=0 long=46; 51: edge=2 long=48; 500: edge=3 long=49 -- line C's value changes in every case and the self-test |
| D11-k3-20 | confirm | same | RESULT grep_lines_from_harnesses=0 candidate_lines=77 refusals=13 files=7 (same 13 lines/7 files the finder lists); scope('dev/audit/harnesses/x.py') admits the |
| D11-k3-21 | confirm | same | RESULT discover_total=9 discover_in_harnesses=0 declared_live_in_harnesses=0 harness_files_with_marker=1 (the one is r10_leaf_solver_closure.py's prose 'Not a l |
| D11-k3-22 | confirm | same | 4 harness detectors: N-dispatch-overreach r10_rca_flush_dispatch.py selftest=False; N-unmetered-reference r10_rca_sav_estimate.py selftest=False; N-silent-stop  |
| D11-k3-23 | confirm | same | dev/audit/harnesses: numeric_or_prod=168 no_pin=142 pin_before_import=25 (finder 141/167); round11: numeric_or_prod=262 no_pin=54 (finder 46/232; my import rege |
| D11-k3-24 | confirm | same | 14 files (all 8 the finder lists, plus boost/advisor/dhw/ci_layout_u4/rca_gate_busy_defer_2/train_overlap_p4 candidates not individually confirmed as tracked-pa |
| D11-k3-25 | confirm | same | 7/7 drivers rc=0 with zero mutants run: mandate '0 mutant(s), 0 not as required'; flow_dispatch 'RESULT mutants=0 survived=0'; delta_review, overlap_p2, overlap |
| D11-k3-26 | confirm | same | rca_entries=190, unlettered_state_unlisted=18 (incl. the finder's RCA-1566-stats-head-moved, RCA-1595-nan-ratchets, R9-1728-stamp-invariant, plus BULK-* entries |
| D11-k3-27 | confirm | same | Under the mutation: bus.sh --self-test '261 checks, 0 failed' rc=0 (150 s; governance.yml:761 runs it), ci_rerun '21 checks, 0 failed', ci_pause '29 checks, 0 f |
| D11-k3-28 | confirm | same | 8200b9e2c7: rc=0, max D5 seat 4447u (s7), D5 s8 4186u, D6 s2 4356u, s3 4080u. 20d2f3a9: rc=1, D5 s8 5008u, D6 s3 5114u. Between them, ordinary merges added +822 |
| D11-k3-29 | confirm | same | baseline 46 passed, 0 failed. Uncontrolled: 17 of 23 members -- WRAP 12/14 (doas env nohup exec time command nice stdbuf setsid timeout builtin !; only sudo and |
| D11-k3-30 | confirm | same | Baseline: 'shallow clone:  true  <- ...', 'branch:         feat', self-test 24 passed, 0 failed. shallow=false constant: 'shallow clone:  false', self-test 24 p |
| D11-k3-31 | confirm | same | Baseline: CLAUDE.md=2 AGENTS.md=0 dev/audit/README.md=0 tests/README.md=2 .cursor/rules/x.mdc=2 tools/audit/x.py=2 custom_components/x.py=0. `git ls-files / pol |
| D11-k3-32 | confirm | same | Baseline: .claude/rules refused=0/10, .cursor/rules 10/10, .agents/skills 2/2, .agents/hooks.json 1/1 (13 of 23 generated files guarded). Perturbed hook: .claud |
| D11-k3-33 | confirm | same | Baseline: green=false after=[], green=true after=[records,stamp,record]. Perturbed: green=false after=[records,stamp,record]. Basename enumerator: 5 of 9 script |

A refute sends its finding to the judge as disputed; it does not kill it. Fields per row in verdicts.jsonl: finder_rerun, null_control, own_metric, own_harness, own_reading, mutation, load1, reason.
