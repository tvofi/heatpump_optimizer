# D6-s5, audit round 12: claim verification of the governance, programme and instrument documents

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. 3118 text units over the 68 files of this round's scope (`FILES.txt`): 2253 claims, 865 with no checkable fact.

| verdict | rows |
|---|---|
| true | 1810 |
| false | 102 |
| stale | 90 |
| unverifiable | 251 |

## Method

1. `text_ledger.py units --dim D6` lists the units; `LEDGER.tsv` holds one row each.
2. Each claim row carries one shell command that decides its main assertion, and the line it printed. Nine workers wrote the rows; every contradicted row was then read again against the whole sentence and the deciding code, and an independent reader tried to refute twenty of the least certain ones (one was withdrawn).
3. `replay.py` re-ran all claim commands on the unmodified baseline tree and the printed line is the recorded result. The prescribed export overlays `tools/audit` and the role contracts from main; there three units of `beat_jobs.py.md` are extra and about twenty rows print another value, so verdicts are the baseline's, not the overlay's.
4. `text_ledger.py check --plant` accepts the ledger and refuses a planted sentence.

## Findings

One per document (D6.M3); the count is `stale_rows.py --file <document>`, and `--corrected` takes it to 0. All are severity low, class I5: they mislead a reader or a seat, and none changes the integration's behaviour.

### D6-s5-01 `.claude/skills/steward/SKILL.md`: 10

Symbol: `tests/closure.py:autofix_report`.

- line 17, stale (`fc08aa54b3`): A claim file the branch never wrote (byte-identical to the fork point) is skipped by the guard, so nothing has to be emptied (tests/env_drift.py:2474-2491); INHERITED CLAIMS fires only on an edited file that keeps the baseline's list.
- line 21, false (`52892e561a`): autofix_report also exits 1 when the repair did happen (status 'changed', commit pushed) but measured sites survived (tests/closure.py:2852-2879).
- line 27, false (`073d49804c`): mutation-autofix goes red with status 'changed' (a commit was pushed) when sites survive (tests/closure.py:2852-2879), so red does not mean no commit is coming.
- line 39, false (`547c9f166b`): A PR that did not edit a claim file merges cleanly when main moves it (one-sided change); only branches that also edited it conflict (claim-files.md: a byte-identical file cannot conflict; S5 of this file says the same).
- line 57, false (`1801d046b0`): stamp.py has no check that a branch moved a version; the refusal is pr-contract running 'tools/pr/prepr.sh --version-edit' (.github/workflows/pr-contract.yml:469, tools/pr/prepr.sh:1736-1751). stamp.py bumps from the highest of VERSION and tags.
- line 70, stale (`92ab30b9ad`): dev/audit/README.md no longer wraps stress.py in any lease command (removed in c590ec9805); line 221 only says the lease serialises stress.py. dev/README.md:138 carries the gate_lock.py pointer.
- line 102, stale (`f811966134`): pr-contract reads the body from the REST API at run time, never from the event payload (.github/workflows/pr-contract.yml:185-227); it does run after every unit in ci.yml.
- line 102, stale (`db800d54ee`): The job measures the body as it is when the job runs, after all units (pr-contract.yml:215-227; ci.yml:335-336), so correcting it after the push but before the job runs is read correctly.
- line 105, false (`2de79798ae`): Push-then-edit need not leave a failed run: the synchronize run's pr-contract runs last and reads the corrected body from the API (pr-contract.yml:215-227).
- line 108, false (`9def008f3b`): The head's run reads the body at run time, not at push, so an edit made after the push is what it grades (pr-contract.yml:215-227); no failure need land on the head.

### D6-s5-02 `.claude/workflows/web-fragments.md`: 2

Symbol: `tools/audit/text_ledger.py:units_of`.

- line 10, false (`ea6a2d4498`): GATE says CI's fast, closures and browser jobs run the same run.sh: only fast and arch-instrument run ./tests/run.sh (tests.yml:487, :587), and fast skips stress.py on a pull request (tests.yml:461). It also says tools/ is INERT so no CI job runs a harness: governance.yml runs many tools/audit/seat --self-test steps.
- line 152, false (`aa1b680fc8`): The root is not a parameter: WT, WT_REVIEW and stampPrompt hard-code the container path (web-fragments.md:85-117 and every web-*.js copy); none takes a root argument.

### D6-s5-03 `CLAUDE.md`: 6

Symbol: `tools/policy/policy_lint.mjs:checkPrBody`.

- line 59, false (`a590c0528b`): checkPrBody also admits Dependabot (own contract) and an admitted outside contributor via --outside-author (tools/policy/policy_lint.mjs checkPrBody, decision 0017), so it does not refuse every other author
- line 68, false (`3a0ec467f0`): dev/programme/RULINGS.md, named in this file, is not policy (RULINGS.md:3-4 'holding area below policy'; CLAUDE.md itself says so under the suite section); COMMON.md is also not policy (.github/CODEOWNERS)
- line 134, false (`75ca6a2b45`): D16.md:3-4 says its wording was drafted by the seat, not the owner; D17.md:3 is worded the same way
- line 160, false (`0f34141a62`): objective.json owner_criteria also names D7 (-> dev/governance/decisions/0015-...md); the list omits it
- line 165, stale (`2d1eeb9b7f`): the gate-check family (policy_lint.mjs, brief_lint.mjs, budget_raise_gate.py) moved to tools/policy/ (commit 3b0a39216b); .claude/workflows/ holds audit and web wave scripts
- line 176, false (`226e649382`): not all rulings are verbatim: entries marked 'as recorded' are ones whose words were not kept, and some are the orchestrator's reading (RULINGS.md header lines 12-15)

### D6-s5-04 `dev/README.md`: 8

Symbol: `tools/audit/seat/roster_lib.py:round_branch`.

- line 13, stale (`3631f9a736`): tests/doc_claims.py:3445 _MARKER accepts only R10-* group names and :3444 ROSTER is wave-r10-groups.json; a marker naming a round-11 group (the current roster) is refused as malformed
- line 37, false (`cda999140e`): dev/programme/designs/ is not in the tree (nor at baseline in git); every other listed path exists
- line 77, false (`7daae85385`): dev/governance/roles/ holds 18 contracts; the row lists 9 as the set and omits architect-planner, evaluator, plan-review, proposal-triage and the standing* files
- line 186, stale (`d40df0e9c0`): ci.yml has two more jobs, not three: cancel-superseded (which now also runs the refresh step, ci.yml:184-231) and sweep-self; there is no refresh job
- line 268, stale (`c59f8364b7`): the roster branch is now handoff/audit-r11-roster (roster_lib.py:345-348, newest roster wave-r11) and state_docs.py:118 pushes handoff/audit-r11-plan; the figure draws the r10 names
- line 460, false (`e62ff3e749`): the figure draws four beat jobs: besides roster-drain (rq), plan-beat (plan, docs) and opener (opr) it draws jobs->postmerge.py, the postmerge-drain job (dev/README.md:341, beat_jobs.py:448)
- line 499, stale (`79ab2d4919`): the current roster branch is handoff/audit-r11-roster: roster_lib.py:345-348 derives it from the newest roster (wave-r11-groups.json)
- line 519, false (`0792cff376`): the orchestrator does not land a delivery row: no seat writes a per-PR row, nightly record-autofix rows each merge (.github/workflows/nightly.yml:895; delivery-status-tracking.md item 1; README:119-122)

### D6-s5-05 `dev/audit/README.md`: 13

Symbol: `tests/stress.py:sweep_combinations`.

- line 13, false (`e9debae297`): Not every seat instrument has a --self-test: e.g. tools/audit/seat/wt_sync.sh, a1_dispatch_arms.sh, remerge_main.sh, unread.py, row_position.py, plan_phases.py, verify_eight.py hold no self-test arm
- line 29, stale (`5d8a0dd769`): #201 is closed to comments at its cap; rulings and state comments are posted to #3394 (tools/policy/budget_raise_gate.py:113-123), #201 is only still read
- line 33, stale (`78a510d83b`): standing-roster.md is a retired contract: the role is the roster-drain row of tools/audit/seat/beatd.jobs.json (dev/governance/roles/standing-roster.md:1-7); the instruments named do exist
- line 38, stale (`bb244fcd4f`): the post-merge comment goes to RECORD_ISSUE = #3394, never #201 (tools/audit/seat/record_beat.py:255-256; budget_raise_gate.py:122-123); row, handover and instruments exist
- line 156, stale (`3ffd97127c`): round_branch derives handoff/audit-r<N>-roster from the roster's own number (tools/audit/seat/roster_lib.py:345-348); the newest roster is round 11, so its roster rides handoff/audit-r11-roster, not audit-r10-roster
- line 185, false (`bfeeb35349`): tests/harness.py:27-29 inserts ABSOLUTE paths anchored to its own file (_ROOT from abspath(__file__)), not relative ones; only golden.py opens tests/golden relatively (tests/golden.py:58)
- line 216, false (`6820c3b1c4`): the exclusive gate lease covers tests/stress.py AND tests/harness_headers.py (tests/gate_lock.py:118), and multi-minute scripts take pool slots; not stress.py alone
- line 234, stale (`d407b35c76`): coordinator_scenarios() returns 6 topologies: the five listed plus coord_pv_forecast_sensor (tests/golden.py:882-960)
- line 239, stale (`34d5911124`): sweep_combinations() yields 54 combinations, not 51 (tests/stress.py:3402); build_case, SEASONS, BUILDINGS and the thread pin before numpy hold
- line 241, stale (`ae5bf1078d`): tests/optimality.py has setup (line 32) and mock.patch.object but no `evaluate` symbol; tests/backtest.py:score and the listed price/weather profiles exist
- line 265, false (`9f5c1e7863`): besides the three sleep(0.002) calls there is a sleep(0) GIL yield, _gil_yield() (optimizer.py:1836-1850), called from value_and_gradient (1592) and the memoized objective (1893)
- line 314, stale (`83010500c7`): the sweep has 54 scenarios, not 51 (tests/stress.py:3402); h9_basin_coverage.py was added by 32f309f
- line 315, false (`4db493c4a3`): k1725_blas_kernel_gap.py was added by 95dfc3eb41 (#1726); 613bff1b is a later comment-only commit that touches tests/optimality.py and not the harness

### D6-s5-06 `dev/governance/rules/brief-citations.md`: 7

Symbol: `tools/policy/brief_lint.mjs:checkPathLine`.

- line 19, false (`88837a087c`): No uniqueness is required: lookupPath (tools/policy/brief_lint.mjs:183-188) resolves any basename to the first of several same-named files, even for a token carrying a wrong directory (its comment says ambiguity is not grounds to fail).
- line 20, false (`365811dbfe`): Only the start line is checked against the file length (tools/policy/brief_lint.mjs checkPathLine: `if (start > lineCount)`); a range running past end of file is accepted.
- line 21, stale (`5c8b5e9005`): min_ink_gap is now in the tracked tree outside .claude/ (this rule itself, tools/policy/policy_lint.mjs, a fixture), so symbolInTree finds it and a brief naming it passes untagged.
- line 22, false (`3fb0da4f51`): coordinator_loc is not a key or suffix of tests/structure_budgets.json, so resolveMetricName returns null and the quoted literal `coordinator_loc 10394 <= 10394` raises no metric error (brief_lint.mjs: `if (!metric) continue`). A literal on a real key does error.
- line 24, false (`5bb79af3de`): The arrow form does not check b only: VERSION_DIRECT_RE also captures a, so `VERSION a -> b` yields claims [b, a] and errors on a whenever a differs from the live VERSION (brief_lint.mjs versionLiteralsIn).
- line 26, false (`214672dbb9`): Backticks play no part: symbolCandidates takes bare snake_case/SCREAMING_SNAKE (and module.symbol) tokens with or without backticks, and ignores a backticked camelCase identifier (brief_lint.mjs SNAKE_RE/SCREAM_RE).
- line 36, stale (`e09e481f37`): The GOOD example is out of date: the quoted phrase is at tests/entities.py:26536, not 7305 (brief_lint reports the pin as moved). The BAD example still errors.

### D6-s5-07 `dev/governance/rules/ci-autofix.md`: 3

Symbol: `tests/closure.py:apply_under_scoped_recordings`.

- line 40, false (`592d380cf7`): claims-autofix indeed never reddens, but skip-not-inherited does not answer every unrelated fast failure: a branch moving nothing claimable gets skip-moves-nothing-claimable, an uncomputable three-dot skip-cannot-compare (tests/env_drift.py:1754-1760)
- line 52, false (`e21d517261`): a committed phantom does not stay green: check() prints PHANTOM and returns 1 (closure.py:2617), and the autofix returns skip-manual-repair-owed, which reddens the job (closure.py apply_under_scoped_recordings; tests/entities.py:25296)
- line 74, false (`0f1aa44dd4`): the job dispatches ci.yml only after a GITHUB_TOKEN push AND only when the approve step approved no held CI run; a PAT push or an approval means no dispatch (.github/workflows/tests.yml:2666-2670, 2809)

### D6-s5-08 `dev/governance/rules/claim-files.md`: 1

Symbol: `tools/audit/text_ledger.py:units_of`.

- line 23, false (`dcf4e99b42`): only a pull request that itself changed a claim file can conflict: one byte-identical to its fork point merges cleanly, as claim-files.md:32-34 says

### D6-s5-09 `dev/governance/rules/defect-root-cause.md`: 2

Symbol: `tools/audit/text_ledger.py:units_of`.

- line 4, stale (`4477bd83e1`): tools/audit/briefs/ no longer exists; the dimension and contract briefs live under dev/governance/ (dev/governance/dimensions, roles), so this glob matches nothing
- line 23, false (`b79105a6a7`): No edit-time hook runs no-copies: none of .claude/hooks/*.sh or settings.json names it. The local path built is a pre-PR step, tools/pr/prepr.sh:1195-1209

### D6-s5-10 `dev/governance/rules/gate-scoping.md`: 2

Symbol: `tests/gate_lock.py:slot-take`.

- line 21, false (`2bf9318ee7`): The prepr.sh cap is the pool of four heavy slots (gate_lock.py slot-take/slot-release, tools/pr/prepr.sh:4788-4815), not the exclusive lease that take|renew|release operate; holding that lease by hand does not count against the cap.
- line 48, false (`07f01b3e5e`): --partial is the default (tests/derive_closures.sh:110) and is cleared only on the full arm (:119-120), so --scripts-from (:281) and --cases pass it too, not only --single.

### D6-s5-11 `dev/governance/rules/ratchet-budgets.md`: 1

Symbol: `tools/audit/text_ledger.py:units_of`.

- line 8, stale (`517d649be9`): tools/audit/README.md moved to dev/audit/README.md (tests/layout.json:657); the glob matches no file in the tree

### D6-s5-12 `dev/programme/HANDOVER.md`: 54

Symbol: `tools/audit/seat/closeout.py:main`.

- line 21, stale (`da38dfd6ff`): Round 11 is closed (v11.0.0 is its closeout stamp; VERSION is 11.0.1), so a cold reader is no longer the round-11 orchestrator
- line 29, stale (`f404a41cb0`): RELEASE_NOTES.md now starts at v10.1.12; round 10's stamp sections were trimmed at bcdc0fd21b and are no longer in the file
- line 90, false (`9f2144aea9`): The list omits #3599, which also merged after v7.1.17 (57fa260451) and changed custom_components/heatpump_optimizer/ledger.py
- line 94, stale (`97e718053a`): The merge and stamp shas hold, but RELEASE_NOTES.md no longer has a ## v10.0.0 section (trimmed at bcdc0fd21b); the record is in git at 13cbe48de4
- line 125, stale (`32fb834eb7`): The rule is enforced now: tests/features.py:48668-48724 pins a digest of _compute_baseline_power and demands a REFERENCE_BASIS bump
- line 125, stale (`7458b67e97`): The routed countermeasure has been built (R11-VALVE-REFERENCE): tests/features.py:48670-48724
- line 169, false (`170ac95184`): head -3 never shows the claims-for line: at v10.0.0 it was line 65 (card file line 22); at baseline line 68; RELEASE_NOTES.md also no longer holds ## v10.0.0
- line 184, stale (`2b2c0d9e2e`): wave-r10-groups.json was cut over to wave-r11-groups.json (2026-11-15 owner ruling) and holds no open group; it is no longer the plan of record
- line 184, stale (`ac74cee949`): closeout.py now refuses (rc 2) without --orch-root; there is no default to clear (tools/audit/seat/closeout.py:934-937, changed c64b6c335c)
- line 283, stale (`fadd23846f`): stamp.py no longer reads the gate job: it judges the PRODUCT verdict of the ci.yml push run, so a gate red from a machinery job stamps (tools/release/stamp.py:21-28)
- line 347, false (`ded4c31002`): Neither is in the intake list: the CADENCE carry (d21035c2) and part 2's carries sit on R10-D5-D6-FULL-SCOPE / R10-DIMENSIONS-FULL-COVERAGE marked moved, with no copy on R11-INTAKE-R10-RESIDUE (same at 89acffb1ab)
- line 362, stale (`87c59a7273`): In wave-r10-groups.json only R11-PRE-OBJECTIVE-FUNCTION is after R10-CATALOG-PR; also PARALLEL-PIPELINE did carry that edge when this was written (roster at 9c33821645)
- line 374, stale (`94acee404f`): The r10 roster now has 5 after-edges among R11-PRE groups (e.g. HANDOFF-BOOKKEEPING after RELAY-REBUILD)
- line 423, stale (`91f2678bc5`): In the roster CLAUDE.md is also in R11-PRE-NEW-DIMENSIONS' files and orchestrator.md also in R11-PRE-PARALLEL-PIPELINE's
- line 499, false (`3396484e18`): The group's issues are 2389, 2731, 2999, 3313, 3314, 3369 (also at closure); 2389, 2999 and 3313 are missing
- line 530, stale (`6c199a7d53`): audit-find.js has no CADENCE any more: every dimension runs every round (.claude/workflows/audit-find.js:102)
- line 636, stale (`8484eee65c`): #3602 is merged (2c84a85c8c, 2026-11-16); it is no longer open
- line 679, false (`265d8127ab`): resume.note holds other rulings (remerge_main, speculative gating, day 1 plus shadow), not these four answers; true of every roster revision 2026-11-14/15
- line 679, stale (`f88a8a0f4b`): dev/audit/README.md:103 now records the transfer as ruled out, not as an open item
- line 702, stale (`349e3fd3ab`): dev/programme/RULINGS.md exists now (R11-PRE-RULINGS-FILE merged), so the rulings are not only here
- line 852, stale (`31893b9d31`): closeout.py has had no default --orch-root since c64b6c335c: a run without it refuses (tools/audit/seat/closeout.py:916-937), so the owed proposal is delivered
- line 887, stale (`15779f765f`): standing.md:3 binds only standing-merge.md and standing-dispatch.md; proposal-triage.md:7 is a once-per-round triage seat, not a standing seat on those terms
- line 1048, stale (`6201d3f9dd`): Rule 2 (stamp.py:18-30, product_runs/tests_gate at 787 and 2289) reads the PRODUCT jobs of HEAD ci.yml push runs, not the gate job: a main whose gate is red only from a machinery job stamps
- line 1048, stale (`7a44004724`): The stamp does empty the claim lists, but it no longer strands pre-stamp handoffs: tests/env_drift.py merge_claim_file (claimnotes driver) merges a branch claims over a stamp that emptied the list (tests/entities.py:27519-27550, commit cad31dde12, PC-1113-18)
- line 1081, stale (`dca7972b84`): stamp.py rule 2 reads PRODUCT (ci.status over the jobs, machinery excluded) of up to five ci.yml push runs at HEAD, not the latest run gate job (stamp.py:787-831, 2289-2298)
- line 1105, stale (`5d22a31c7a`): structure.py now prices coordinator.py module-level helpers handed the coordinator like methods (tests/structure.py:182-188, 1587-1592, #1686), so moving a body into _helper(self, ...) no longer erases references
- line 1200, stale (`3ba790ecd4`): --orch-root has no default and closeout refuses without it, rc 2 (closeout.py:916-918, 934-937, commit c64b6c335c), so --apply with its default cannot delete the state directory
- line 1200, stale (`8eeef80b6f`): step_local is at closeout.py:316 and main() at 906; --orch-root defaults to empty (refused), not ~/hpo-orch; the keep-orch default ledger,state still holds (line 941)
- line 1200, stale (`53a6459a78`): The default is already fixed: --orch-root is required with no default (closeout.py:916-918, 934-937)
- line 1225, stale (`f8c08d6200`): update_pr.sh now detaches any clean, pushed worktree on the branch under the state dir, a retired seat or merge train one included, when no live process holds it (update_pr.sh:99-110, commit 9da1b3081c), not only instrument worktrees
- line 1225, stale (`1963c8815f`): The repair is built: update_pr.sh:99-110 frees a worktree with no live process that is clean and on origin (R11-CARRY-RELAY-P12)
- line 1247, false (`15ef40b873`): sweep_selftest.py is a module with no entry point: running it prints nothing. The count comes from python3 tools/ci/sweep.py --self-test (sweep.py:550-557). The merge sha 1791869fdb is right
- line 1309, stale (`ca3970e60f`): prune_refs.tip_ages re-reads a failed batch one sha at a time, so only the missing tip is left without an age (prune_refs.py:391-414, commit c64b6c335c)
- line 1309, false (`c225cf8704`): The quoted command prints nothing: the pre-bash comment PR (#3585, merge c130ae9856) is already contained in v7.1.17, so it is outside v7.1.17..v10.0.0. retarget.py and the runbook directory are not in the tree
- line 1442, stale (`8c6001034f`): merge_pr.sh:558 admits UNSTABLE after the merge-stage classify passes; a red on an optional context no longer stops it (self-test merge_pr.sh:482-488). The nightly-status half holds (tests.yml:1592-1612)
- line 1458, false (`6caf361a90`): body_push.sh:281 runs ci_predict.py, whose ungated layout arm runs tests/layout.py guard on every default call (ci_predict.py:486-506, 1456-1468, commit d31b1bc18a of 2026-10-24)
- line 1472, stale (`7640282260`): The shared helper exists: tools/audit/seat/mutant_run.py runs mutants in a git-archive copy by default, and --in-place uses dev/audit/harnesses/mutant_guard.py, restoring on SIGTERM, SIGINT and exit (R10-FLY-MUTANT-RESTORE stage done, PR 3060). A SIGKILL can still leave an in-place tree mutated
- line 1487, false (`fb6ba86058`): A detached worktree has no open-PR check: a clean, old, unused one whose head any remote ref holds, an open PR head included, is removed as on-remote (worktree_gc.sh:976-999, head_on_remote 746-750). The open-PR keep applies to branch worktrees only. --dry-run, locking and the untracked-file FULL half hold
- line 1508, stale (`8c335453f2`): Governance no longer has a pull_request trigger: it is a callee of ci.yml (governance.yml:16-33), and [edited] fires on the CI workflow (ci.yml on: pull_request types), whose run list is the body-edit clock
- line 1546, stale (`588a06a8a9`): The root-cause document and its harness are both in the tree at dev/audit/rca/ and dev/audit/harnesses/, not only on the handoff-wip ref
- line 1546, stale (`3099de953b`): Roster group R11-PRE-RCA-LATCH-CLAUSES carries the record and its two drafted texts and is done (wave-r11-groups.json)
- line 1559, stale (`311a921566`): The organization-transfer item is already amended (dev/audit/README.md:103 says it is ruled out) and R10-PLAYBOOK-ROUND-START is done; only the 2026-11-11 soak step (README.md:60-63) still reads as before
- line 1559, false (`2a5f6dc546`): dev/audit/README.md is policy: it is listed in POLICY_GLOBS (tools/policy/policy_lint.mjs, /^dev/audit/README.md$/) and code-owned by @tvofi (.github/CODEOWNERS:65)
- line 1593, stale (`b9fef8b2b8`): .github/dependabot.yml has a weekly github-actions entry that bumps the SHA-pinned uses: refs and their tag comments, so a lane does sweep them for staleness
- line 1613, stale (`2c23c56021`): The tick now prints UNDISPATCHED for a carries-open group whose gate is open with no seat ref (orchestrator_tick.py:5890-5915, commit 2e8a2e0b0e of 2026-11-15, R11-PRE-ACK-COMPLETION)
- line 1620, stale (`128ad51d4e`): cloud_dispatch.py:1119-1126 admits a designer or design reviewer for a group below L with --design-requested <handoff-wip ref> on a recorded design departure
- line 1621, stale (`350099de2a`): Train and relay now refuse to run from a checkout behind the promoted tools ref: train.sh:66-80 (pr_tools_fresh) and cloud_relay.sh:1215-1228 (RELAY-STALE)
- line 1626, stale (`b515811946`): review_packet.py:266-270 dispatches with introduced-red: pending while the self-test job still runs, instead of holding the reviewer
- line 1627, stale (`75a67be0e4`): merge_train.py:2150-2165 holds a per-repository flock, so a second train on main is refused whatever its state dir
- line 1628, stale (`3d24e5c684`): body_push.sh:227-240 runs ref_privacy body-lines before keeping a refused body and keeps nothing on origin when it fails
- line 1629, stale (`5fc298eac1`): The claimnotes merge driver now merges a pre-stamp branch claims over the emptying stamp (tests/entities.py:27538, env_drift.py merge_claim_file, commit cad31dde12)
- line 1632, stale (`a93d794325`): tools/audit/seat/ledger.py prints MERGE-READY for a PR with a merge verdict at, or carried to, the live head (ledger.py:855-900, 1366-1385, PC-1113-22)
- line 1639, stale (`bb3d09606a`): The quoted enumerator command now refuses with rc 2: closeout.py requires --orch-root (closeout.py:916-937). The counts themselves are a dated reading of 2026-11-14
- line 1652, false (`0f4c12bb0b`): tests.yml matrixes one interpreter only, python-version ["3.14"] (tests.yml:242-244); 3.13 is still the declared floor but the suite no longer runs on it (comment at 226-238)

### D6-s5-13 `dev/programme/RULINGS.md`: 1

Symbol: `tools/audit/text_ledger.py:units_of`.

- line 27, stale (`1fa39afe11`): The mandate's stated end 2026-12-15T12:00Z (dev/programme/RULINGS.md:27-28) is before the baseline commit date 2026-12-22; the tree records no successor mandate, so it is not current.

### D6-s5-14 `tests/README.md`: 16

Symbol: `tests/closure.py:select`.

- line 3, false (`e41a261117`): threadpoolctl is also needed: manifest.json:28 requires it, tests/features.py:7269 imports it, and requirements-ci.txt:829 pins it; the list omits it.
- line 28, false (`94e5f9ebd3`): A card change selects 9 scripts and not frontend.py: arch_score_head, deployment_shape, doc_claims, entities, features, harness_headers, plan_view, card.mjs, card_drift (tests/closure.py:3373 select).
- line 28, false (`a12bbe5e65`): Scoping is not pull-request only: CI passes GATE_SCOPE=auto on the merge queue, workflow_dispatch and light pushes too (.github/workflows/tests.yml:452-456).
- line 84, false (`67a929181f`): Five closures are widened by rule, not three: also card_drift.mjs (PRODUCERS) and features.py (folds dst_checks.py) (tests/closure.py:1906-1966).
- line 84, false (`c7c237c1b3`): env_drift.py does not always run on a custom_components change: frontend assets (the card) are excluded from its closure and from the always-run rule, and quality_scale.yaml is never widened (tests/closure.py:1903, select touched_integration).
- line 108, stale (`3604739843`): A tests/card.mjs change now selects 4: doc_claims.py, plan_view.py, card.mjs, card_drift.mjs.
- line 109, stale (`5d1d1a6b78`): A card JavaScript change now selects 9 scripts (adds arch_score_head, deployment_shape, doc_claims, harness_headers), not 5.
- line 110, stale (`255e932d48`): That config-flow change now selects 24 scripts, not 4.
- line 111, stale (`4da9506125`): optimizer.py now selects 38 of 44; six are skipped (arch_score, frontend, ha_contract, layout, md_tables, open_meteo), not 14 run and two skipped.
- line 180, stale (`a03848fa46`): The closures job always runs (if: !cancelled()); on a skip diff a fast arm re-derives the case and the job reports success, not skipped (.github/workflows/tests.yml:2128-2160).
- line 180, stale (`74f236de77`): No skipped closures check appears: on the skip case the job reports success without re-deriving the table (.github/workflows/tests.yml Fast arm).
- line 228, stale (`55eb645745`): There are 7 DIVERGENT entries and all cite #577, the issue holding their disposition, not four entries each naming the issue that found it (tests/ha_contract.py:489-590, 865).
- line 285, false (`c9b2b8ac49`): 57 fixtures (50 plan scenarios, 6 coordinator captures, config_flow), not 55; and strict is not the only place committed fixtures are compared: env_drift.py judges its capture against them (tests/env_drift.py:1309, :3185).
- line 376, false (`4e408af43a`): The other Node harnesses do not require the variable: card_browser.mjs:67, card_drift.mjs:750 and setup_qa_render.mjs:22 all fall back to the hashed default path; only card.mjs adds the legacy unhashed fallback.
- line 438, false (`7a034ffcca`): card_browser.mjs does gate pull requests: its job tests / browser is a required unit of the gate check (tools/ci/gate.py:96-101, UNITS in prelude.py).
- line 452, false (`265612db3e`): The browser job is not unconditional: its steps stand down on a light run or a lane-skip and the job reports success (.github/workflows/tests.yml:595-635).

### D6-s5-15 `tools/audit/archscore/ABOUT.md`: 9

Symbol: `tools/audit/archscore/metrics/hub_solve_writes.py:measure`.

- line 37, false (`05c4bff31f`): ARCHSCORE_ABLATE has no switch for C12 or C13 (both table rows): footprint._value/_plumbing and hub_solve_writes.ROOTS are unconditional (tools/audit/archscore/vector.py:172-187 lists the switches). C2b has none of its own either; only "C2" drops computed_attr_access (tools/audit/archscore/vector.py:204).
- line 166, stale (`a766ed0054`): tests/arch_score_head.py:52 is now an empty table (CYCLE_HUB_WRITERS = {}), so it lists no event-write producers, and hub_solve_writes on the baseline tree measures 0, not 41 (vector.py output).
- line 174, stale (`19a93db838`): The baseline tree measures hub_solve_writes 0, not 41 (tools/audit/archscore/metrics/hub_solve_writes.py measure; also vector.py output).
- line 268, false (`49a588560f`): No census counts a computed import: the string "dynamic:computed" exists nowhere in the code; tools/audit/archscore/metrics/layering.py:_dynamic_name returns None for a computed name (:298-350), so it is left out.
- line 273, stale (`15137959d9`): The tops binding check is at tools/audit/archscore/metrics/common.py:263, not :275 (line 275 is inside _add_fn/_add_cls). The unpacking limit itself holds.
- line 395, stale (`6629f1003c`): The measured pair is from an older tree: the baseline reads 9 gap-tolerant copies (vector.py) and the ratchet budget is 3 (tests/structure_budgets.json duplication_copies), not 59 shared / 87.
- line 397, false (`2c4c3d49f2`): rt_04b_dup_pass_interleave is recorded WORSENS, not NULL (calibration/expected.json); measured, pass junk everywhere raises coord_footprint 2617 -> 2622.
- line 403, stale (`88131b557f`): a1_G2_dedupe is recorded IMPROVES (admissible), since C25 (the doc says so itself in its C25 section); calibration/expected.json.
- line 418, stale (`bfa80d0eea`): The named example a1_G2_dedupe reads IMPROVES, not NULL (calibration/expected.json); only its duplication_copies term is unchanged (87 -> 87 measured).

### D6-s5-16 `tools/audit/seat/INSTRUMENTS.md`: 5

Symbol: `tools/audit/seat/bare_array.py:doc_sites`.

- line 9, false (`5c4ddea7b4`): dev/audit/README.md indexes no harness list: it names one harness file (dev/audit/README.md:146); almost every file in dev/audit/harnesses/ is absent from it. (dev/audit/harnesses/ and fixer.md step 18 themselves do hold.)
- line 71, false (`2347bc7893`): handoff_push.sh neither sources nor calls delivery_row.sh and writes no delivery row (its header, tools/audit/seat/handoff_push.sh:9); the sourcing scripts are open_pr.sh:26 and update_pr.sh:38 (bus.sh runs it at line 2328)
- line 75, false (`7d718c3d0c`): Not every seat instrument reads under gh_read: verdict_audit.py:81 (`gh pr list` through its own sh()), run_twins.py, pulse.py and pr_cap.py call gh through bare subprocess.run and never import gh_read, so its retry/backoff rule does not apply to them
- line 151, stale (`cdfef88d5c`): bare_array.py refuses three bash-3.2 failures: bare array, case pattern without ( in a substitution, and a here-document inside $( ) with a non-neutral body (doc_sites, bare_array.py:235 unions sites + case_sites + doc_sites; docstring line 2 says three)
- line 155, false (`1bbf864003`): update_pr.sh merges origin/main only when the PR is DIRTY or `git merge-tree --write-tree origin/main HEAD` conflicts (ruling R4; update_pr.sh:131-132), not on every run; its own instrument page says so

### D6-s5-17 `tools/audit/seat/instruments/app_push.sh.md`: 1

Symbol: `tools/pr/app_push.sh:row_only_verdict`.

- line 3, false (`719f59cf24`): The path also accepts a modified row, not only an added one: row_only_verdict takes `A<TAB>row` or `M<TAB>row` (tools/pr/app_push.sh row_only_verdict; its header says "added or modified").

### D6-s5-18 `tools/audit/seat/instruments/beat_jobs.py.md`: 2

Symbol: `tools/audit/seat/beat_jobs.py:ROWS`.

- line 3, false (`ace4170289`): The row list omits loop-cwd and cp-owed (beat_jobs.py ROWS, :214-217); and roster-drain runs roster_queue.py pass, not run (beat_jobs.py roster_drain).
- line 3, false (`067c1d7bc5`): The row never writes PUSH-REFUSED: a refused push returns rc 1 with the OWED line first, so only OWED reaches the digest (beat_jobs.py selftest_absorb; selftest_absorb.py beat).

### D6-s5-19 `tools/audit/seat/instruments/body_push.sh.md`: 2

Symbol: `tools/audit/seat/body_push.sh:refuse`.

- line 3, false (`26342c29af`): the message does not end in the Code: line: body_push.sh then appends a Prepr:/Prepr-absent: line (tools/audit/seat/body_push.sh:382-383)
- line 21, false (`4b18e7b6d1`): refusals after the body exists that exit 1 without keeping it: no predictor, unreadable or mismatched handoff/<topic>, the commit push guard (tools/audit/seat/body_push.sh:280,292-303); only calls to refuse() keep

### D6-s5-20 `tools/audit/seat/instruments/bus.sh.md`: 4

Symbol: `tools/audit/seat/bus.sh:train_add`.

- line 3, false (`3b70c17d7a`): not every merge verdict is added: a PR listed in the cloud-handoff-hold file is skipped with "BUS train-add <pr> held" (tools/audit/seat/bus.sh train_add)
- line 3, false (`dccdc0ae97`): dispatch is not the only writer (dispatch-handoff, rekey and adopt also append to $S/dispatched); the Re-cut note works only for a fourth round (at 4+ blocked rounds only --past-three), and a mechanical latest block needs neither (bus.sh three_rounds)
- line 62, stale (`b1007fb99b`): bus.sh dispatch no longer reads any delivery row and has no dependabot case (tools/audit/seat/bus.sh:154-155, "dispatch no longer reads it (card C5)")
- line 62, false (`36ac092a5f`): a reader does key on the topic record: cloud_relay.sh topic_verdict looks up "topic:<topic>" in $bus/dispatched (and bus.sh rekey/handoffdup read it); the tip and duplicate refusals hold

### D6-s5-21 `tools/audit/seat/instruments/ci_probe.py.md`: 1

Symbol: `tools/audit/seat/ci_probe.py:main`.

- line 3, false (`4dd40ccf3a`): The subcommand list omits sarif-upload, dismiss-alert and workflow-disable (ci_probe.py docstring and parser).

### D6-s5-22 `tools/audit/seat/instruments/cloud_dispatch.py.md`: 2

Symbol: `tools/audit/seat/cloud_dispatch.py:GROUP_FLAGS`.

- line 3, false (`183acdc8eb`): With --group the refused flags also include --design (GROUP_FLAGS in cloud_dispatch.py: brief, design, env_id, out, publish, repo, topic); the doc list of unconsumed flags omits --design. The rest of the sentence (brief order, head default, model family refusal) matches
- line 96, false (`05f6cb69b0`): Not only L and XL groups are accepted: a designer or design-reviewer seat for a smaller group is admitted with --design-requested <handoff-wip ref> whose BLOCKED.md has a `Design departure:` line (cloud_dispatch.py dispatch_group, design_requested)

### D6-s5-23 `tools/audit/seat/instruments/cloud_relay.sh.md`: 9

Symbol: `tools/audit/seat/cloud_relay.sh:unposted`.

- line 3, false (`e321319dd5`): the ledger is also written without any push-verdict: the delivered guard records the ref when review/<pr> already carries the tree and returns (cloud_relay.sh relay(), DELIVERED GUARD); the listed refusals hold
- line 3, false (`7ccdc4c16e`): only POSTED is written to the log: unposted() just echoes "UNPOSTED #pr: why" to stderr and writes no OWED line to --log (cloud_relay.sh:192-193)
- line 3, false (`52cd12d809`): confirm_arm itself runs gh pr list when pass() left no open-PR listing file (cloud_relay.sh confirm_arm)
- line 3, false (`2f22ea6593`): reviewer-fire is opened in the ledger (ledger_open, cloud_relay.sh job_tail) and never written to the log, which keeps only POSTED lines
- line 3, false (`de3ad32029`): a handoff ahead of the head with no body ref is not silent: it prints HELD-NOBODY and is owed handoff-held NOBODY (cloud_relay.sh handoff_arm); only a handoff already inside the head does nothing
- line 3, false (`636afafdf7`): handoff-no-pr and hold-stale are published in handoff_level before the loop, but handoff-body-unapplied is published only after it (level_set at the end of handoff_arm)
- line 3, stale (`bddf4cd4a6`): the update is now a detached job outside the relay's process tree: the loop's reap never reaches it (cloud_relay.sh job comment and launch; "neither the relay's exit reap nor a signal ... reaches the wrapper")
- line 3, false (`6b17ac72f0`): the level also excludes state refs (audit-r<N>-plan/roster) and topics whose PR merged at or after the tip's time (tools/audit/seat/ledger.py handoff_level), missing from the listed conditions
- line 234, false (`3f6f915806`): RED does not refuse: it holds (HELD-PENDING-CI-RED, rc 75) and is refused only after HPO_RELAY_PENDING_RED_SECS (21600 s); a moved head is not refused when review_carry answers CARRY (cloud_relay.sh relay() pending-ci block)

### D6-s5-24 `tools/audit/seat/instruments/delivery_row.sh.md`: 1

Symbol: `tools/audit/seat/handoff_push.sh:main`.

- line 3, false (`3e8d685dc2`): handoff_push.sh does not source delivery_row.sh and writes no row (handoff_push.sh:4); only open_pr.sh and update_pr.sh do.

### D6-s5-25 `tools/audit/seat/instruments/head_ready.py.md`: 1

Symbol: `tools/audit/seat/head_ready.py:TABLE`.

- line 3, stale (`82d77172e1`): the ruling is recorded (dev/programme/RULINGS.md, Round 12 readiness rulings, 2026-12-22), yet the row still refuses at every stage at the baseline (tools/audit/seat/head_ready.py TABLE), so 'until recorded' does not hold

### D6-s5-26 `tools/audit/seat/instruments/hooks_setup.py.md`: 1

Symbol: `tools/audit/seat/hooks/git_identity.py:main`.

- line 12, false (`3aac3b8b6a`): Only liveness.py requires a directory. git_identity.py prints "UNREADABLE git-identity ..." and seat_interpreter.py runs seat_venv --check and prints SEAT-INTERPRETER when orch-checkout names no directory (seat_interpreter.py only tests that the file exists).

### D6-s5-27 `tools/audit/seat/instruments/merge_train.py.md`: 9

Symbol: `tools/audit/seat/merge_train.py:Train.drain_order`.

- line 3, false (`feb30208a3`): Not every budget change goes serial: a structure_budgets.json change with no raise that the merge selection grades joins the batch (merge_train.py structure_measured; merge_fastpath.py:70).
- line 3, false (`824506b31c`): Under --overlap (the recommended default) a red main is only logged and admission proceeds; and a main moved before a merge is re-proved up to --main-moved-tries, not stopped (merge_train.py main_green, _batch).
- line 3, false (`f1c2525f4d`): A Stop after the merge API call is not global under --skip-bad: it is logged SKIP post-merge for that entry and the train continues; only a red main stays global (merge_train.py _batch).
- line 3, false (`6a28350658`): drain_order ranks outside and critical-path entries as ONE tier, unordered between them; outside entries do not precede critical-path ones (merge_train.py:5817-5840).
- line 3, false (`0e1da0713d`): An unread pull request raises a Stop with no OUTSIDE class and cannot name a fork (merge_train.py fork_head); only refusals and stale copies carry [OUTSIDE].
- line 3, stale (`181804f082`): Same-verdict re-admission also covers PRE-FLIGHT, TIMEOUT, MAIN-MOVED and HEAD-MOVED skips and a moved skipped head, not only HOLDER and BRANCH-POLICY (merge_train.py READMIT_SAME_VERDICT, already_held).
- line 3, stale (`dbe4f6707b`): polls no longer bounds the wait: a deferral whose deciding run is in progress is bounded by that run deadline instead (merge_train.py wait_ci, _sibling_in_deadline).
- line 3, stale (`b679074386`): The diff base is the main commit CI merged the head into (ci_merge); git merge-base origin/main is only the fallback (merge_train.py:3123-3155).
- line 3, stale (`cbc84fb99c`): A red head job now also reads the run title through the API and fetches and rev-parses the CI merge commit, beyond one job-step read and three git reads (merge_train.py ci_merge).

### D6-s5-28 `tools/audit/seat/instruments/mutant_run.py.md`: 1

Symbol: `tools/audit/seat/mutant_run.py:RECORDED_DIR`.

- line 3, false (`be6eed0172`): The recorded seconds come from the per-script file tests/closures_recorded/<script>.json (mutant_run.py RECORDED_DIR, recorded_seconds), not from tests/closures.json. The rest (3x the slower of that and this host baseline, 60 s floor, --timeout / MUTANT_RUN_TIMEOUT_S override) holds

### D6-s5-29 `tools/audit/seat/instruments/orchestrator_tick.py.md`: 1

Symbol: `tools/audit/seat/tick_loop.sh:interval`.

- line 3, stale (`d18d1aec4d`): The tick is now driven by tick_loop.sh, run detached "in place of a seat looping the tick", at a 300 s default (instruments/tick_loop.sh.md; tick_loop.sh:66), not by a watcher seat on a ~4-minute loop.

### D6-s5-30 `tools/audit/seat/instruments/owner_only.py.md`: 1

Symbol: `tools/audit/seat/owner_only.py:credential_named`.

- line 19, false (`725b78b360`): PAT, PEM and NETRC match only as a whole segment, not as an ending (owner_only.py CREDENTIAL_WORD), and TOKEN_VAR names such as HPO_PUSH_URL are matched by whole name

### D6-s5-31 `tools/audit/seat/instruments/plan_page.py.md`: 2

Symbol: `tools/audit/seat/plan_page.py:_TEMPLATE`.

- line 3, false (`724524deb3`): The open-issues projection is not the first section: the page template draws hero, capacity strip, swimlanes, capacity section and the status counts, then phases, then the issues chart (plan_page.py _TEMPLATE). The same page’s Layout bullet says so. The rest (close at last carrying group, closed dropped, unplanned flat, omitted without gh) holds
- line 36, false (`0163891e03`): Two parts fail: the phases section is drawn below the swimlanes and status counts, not above the group lanes (plan_page.py _TEMPLATE, {{svg}} precedes {{phases}}); and without --phases it takes the file of the plan’s own round (discover(repo, round_n=plan.generated.round), plan_phases.py:discover), falling back to the highest-numbered one only when the plan names no round

### D6-s5-32 `tools/audit/seat/instruments/probe_bridge.py.md`: 1

Symbol: `tools/audit/seat/probe_bridge.py:self_test`.

- line 3, false (`b4843bb896`): the self-test step runs only when the diff reaches it (steps.scope.outputs.probe-bridge) and the whole instrument-self-tests job skips on a product-only PR (machinery false): not on every pull request (governance.yml)

### D6-s5-33 `tools/audit/seat/instruments/regret_oracle.py.md`: 1

Symbol: `tools/audit/regret_oracle.py:self_test`.

- line 3, false (`5e6ee36347`): CI runs the regret self-test in governance.yml's instrument-self-tests job (governance.yml ~line 980), not in tests.yml's arch-instrument job

### D6-s5-34 `tools/audit/seat/instruments/review_carry.py.md`: 1

Symbol: `tools/audit/seat/cloud_relay.sh:relay`.

- line 3, false (`5218526ec3`): bus.sh dispatch is not the other caller alone: cloud_relay.sh also runs review_carry.py --verdict-only (pending-ci and handoff verdict arms)

### D6-s5-35 `tools/audit/seat/instruments/review_packet.py.md`: 1

Symbol: `tools/audit/seat/review_packet.py:SIGNALS`.

- line 3, false (`03ac5166e3`): The refusal list omits two signals that refuse: figure-lint (figure_lint.mjs refused the body) and moved-head (the pull request head is not the dispatched one), both appended to refusals in review_packet.py build() and named in its SIGNALS tuple. The listed ones are all present

### D6-s5-36 `tools/audit/seat/instruments/roster_lib.py.md`: 2

Symbol: `tools/audit/seat/roster_lib.py:brief_lines`.

- line 3, false (`12819ffd76`): There is a second CLI: `brief-lines <roster-ref> <branch>` (roster_lib.py __main__), which prepr.sh calls.
- line 3, false (`fe9aa11f93`): The subcommand is `brief-lines` (hyphen). `brief_lines <ref> <branch>` falls through to sys.exit(__doc__) with rc 1 (roster_lib.py __main__).

### D6-s5-37 `tools/audit/seat/instruments/scorecard.py.md`: 1

Symbol: `tools/audit/seat/scorecard.py:line_a`.

- line 8, false (`0e2dc16670`): a run that concluded success counts as gate success even with no cached job listing (scorecard.py line_a: 'success' if r['c']=='success' else gate.get(id,'unread')); only non-success runs without a listing are unread

### D6-s5-38 `tools/audit/seat/instruments/toolchain.py.md`: 1

Symbol: `tools/audit/seat/toolchain.py:SEAT_PATHS`.

- line 3, false (`6dd945ffa5`): The ref name and seat paths are repeated outside toolchain.py: tools/audit/seat/cloud_relay.sh:613 TOOLS_REF=toolchain/stable, tick_loop.sh:120 CODE_PATHS=(same three paths), beatd.py:117 SEAT_PATHS (two of them).

### D6-s5-39 `tools/audit/seat/sweep_template.md`: 6

Symbol: `tools/plan/replan.py:DEFAULT_CAPS`.

- line 35, stale (`f234e12532`): replan.py DEFAULT_CAPS slots is 20 (tools/plan/replan.py:151, owner cap since 2026-11-07), not 10; --slots help says default 20
- line 36, stale (`0866f76733`): replan.py DEFAULT_CAPS seats is 20 (tools/plan/replan.py:152), not 99
- line 55, false (`478641c72f`): accept needs value=<ISO> (sweep_gantt.py:31-32,108-127); 'accept [until=]' as the table gives it is not honoured (GANTT-ACK-STALE); the table omits value=
- line 68, stale (`5360d49f8f`): owner's open-PR cap is 20 (tools/plan/replan.py:151; production goes above it, dev/programme/RULINGS.md:234-236), not 6-10; pr_cap gates only in-progress roster groups at 6 (pr_cap.py:64); no '3 handoffs' rule in RULINGS or code
- line 68, false (`888115979b`): orchestrator.md section 5 (lines 83-145) says neither; nearest is section 5b (handoff with no PR gets an opener) and the critical-path-only dispatch rule
- line 78, false (`89673698ec`): when replan fails (the PLAN UNAVAILABLE arm the sentence says to re-run) plan_beat returns before state_docs.py, so no doc is pushed (beat_jobs.py:469-475); docs are pushed only when plan_page refuses inside state_docs

## Read as holding

These sentences are loose or abbreviated, or are dated history; a strict reading finds an exception, the sentence in its context holds. They are rowed `true`.

- `dev/README.md#8401b23317`
- `dev/README.md#f45d1de5be`
- `dev/README.md#b35ce5f1c8`
- `dev/README.md#94052d506f`
- `dev/README.md#4fa5bcbc30`
- `dev/audit/README.md#6086393361`
- `dev/governance/rules/ratchet-budgets.md#279da12807`
- `dev/programme/HANDOVER.md#516bf32af5`
- `dev/programme/HANDOVER.md#5b53de0bb8`
- `dev/programme/HANDOVER.md#11a3da9d27`
- `dev/programme/HANDOVER.md#ed147f6c5a`
- `dev/programme/HANDOVER.md#66e14bcc61`
- `dev/programme/HANDOVER.md#a0969b4569`
- `dev/programme/HANDOVER.md#38ffeed6f4`
- `dev/programme/HANDOVER.md#668fd0996d`
- `dev/programme/HANDOVER.md#34b0bb3916`
- `dev/programme/HANDOVER.md#d850206826`
- `dev/programme/HANDOVER.md#e9007f5ee6`
- `dev/programme/HANDOVER.md#139728fb96`
- `dev/programme/RULINGS.md#55be7314f9`
- `dev/programme/RULINGS.md#26ce6db2e6`
- `dev/programme/RULINGS.md#657be2a117`
- `dev/programme/RULINGS.md#2276f7964f`
- `dev/programme/RULINGS.md#10ba6a2e00`
- `tests/README.md#4524528426`
- `tests/README.md#900dab09ac`
- `tools/audit/archscore/ABOUT.md#e3d64ce4ef`
- `tools/audit/seat/INSTRUMENTS.md#2182f69326`
- `tools/audit/seat/instruments/body_patch.sh.md#f80369dae2`
- `tools/audit/seat/instruments/bus.sh.md#b0bbeb10a7`
- `tools/audit/seat/instruments/bus.sh.md#1099218be7`
- `tools/audit/seat/instruments/bus.sh.md#89eb4c379b`
- `tools/audit/seat/instruments/cloud_dispatch.py.md#cfbcb15caa`
- `tools/audit/seat/instruments/cloud_dispatch.py.md#6b1786059e`
- `tools/audit/seat/instruments/cloud_dispatch.py.md#ea1c61a842`
- `tools/audit/seat/instruments/cloud_dispatch.py.md#1a9e8cb03e`
- `tools/audit/seat/instruments/cloud_relay.sh.md#86f85d931c`
- `tools/audit/seat/instruments/cloud_relay.sh.md#25300e4c1f`
- `tools/audit/seat/instruments/cloud_relay.sh.md#0279bf2ebb`
- `tools/audit/seat/instruments/cloud_relay.sh.md#8086f6d23a`
- `tools/audit/seat/instruments/gantt_drift.py.md#142e8b9d42`
- `tools/audit/seat/instruments/merge_train.py.md#7301be6ec4`
- `tools/audit/seat/instruments/merge_train.py.md#b07def0903`
- `tools/audit/seat/instruments/merge_train.py.md#c2bb0e3799`
- `tools/audit/seat/instruments/merge_train.py.md#8995f08ac7`
- `tools/audit/seat/instruments/moved_paths.py.md#d3126aff25`
- `tools/audit/seat/instruments/open_pr.sh.md#e062922763`
- `tools/audit/seat/instruments/open_pr.sh.md#30268ae1c3`
- `tools/audit/seat/instruments/orchestrator_tick.py.md#48c1253284`
- `tools/audit/seat/instruments/orchestrator_tick.py.md#5ddd1ec89e`
- `tools/audit/seat/instruments/orchestrator_tick.py.md#2c01c7c774`
- `tools/audit/seat/instruments/owner_only.py.md#c9c5e72174`
- `tools/audit/seat/instruments/pulse.py.md#1c96c9e386`
- `tools/audit/seat/instruments/tick_loop.sh.md#43c078ad6b`
- `tools/audit/seat/sweep_template.md#e9778f4812`
- `tools/audit/seat/sweep_template.md#1ccb659430`

## Non-findings

- No unit of the 68 files is missing from the ledger, and an unrowed one is refused: unrowed=0 plant_refused=1 units=3118
- Every recorded result reproduces on the baseline: replayed=2253 mismatch=0
- No sentence of SECURITY.md is contradicted by the tree: 0 of 5 claims (3 unverifiable)
- No sentence of dev/governance/rules/finding-propagation.md is contradicted by the tree: 0 of 12 claims (1 unverifiable)
- No sentence of dev/governance/rules/writing-for-agents.md is contradicted by the tree: 0 of 13 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/body_patch.sh.md is contradicted by the tree: 0 of 11 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/carry_fold.py.md is contradicted by the tree: 0 of 5 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/check_scopes.py.md is contradicted by the tree: 0 of 7 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/features_block.py.md is contradicted by the tree: 0 of 5 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/finder_overlap.py.md is contradicted by the tree: 0 of 14 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/fold_ledger.py.md is contradicted by the tree: 0 of 5 claims (1 unverifiable)
- No sentence of tools/audit/seat/instruments/gantt_drift.py.md is contradicted by the tree: 0 of 5 claims (1 unverifiable)
- No sentence of tools/audit/seat/instruments/loop_ledger.py.md is contradicted by the tree: 0 of 28 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/machinery_ratchet.py.md is contradicted by the tree: 0 of 5 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/moved_paths.py.md is contradicted by the tree: 0 of 3 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/nightly_ha_local.sh.md is contradicted by the tree: 0 of 4 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/open_pr.sh.md is contradicted by the tree: 0 of 19 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/outside.py.md is contradicted by the tree: 0 of 10 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/plan_audit.py.md is contradicted by the tree: 0 of 11 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/plant_recall.py.md is contradicted by the tree: 0 of 12 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/pulse.py.md is contradicted by the tree: 0 of 8 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/review_strength.py.md is contradicted by the tree: 0 of 4 claims (1 unverifiable)
- No sentence of tools/audit/seat/instruments/role_pack.py.md is contradicted by the tree: 0 of 7 claims (2 unverifiable)
- No sentence of tools/audit/seat/instruments/seat_gen.py.md is contradicted by the tree: 0 of 7 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/selftest_absorb.py.md is contradicted by the tree: 0 of 8 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/state_docs.py.md is contradicted by the tree: 0 of 16 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/survivor_list.py.md is contradicted by the tree: 0 of 5 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/text_ledger.py.md is contradicted by the tree: 0 of 3 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/tick_loop.sh.md is contradicted by the tree: 0 of 19 claims (0 unverifiable)
- No sentence of tools/audit/seat/instruments/token_ledger.py.md is contradicted by the tree: 0 of 11 claims (0 unverifiable)
- No sentence of tools/pr/README.md is contradicted by the tree: 0 of 2 claims (0 unverifiable)

## Not finished

- D6.M2: 251 claim rows end unverifiable: GitHub history, host or session state, or an owner decision decides them (largest: dev/programme/HANDOVER.md 163).
- D6.M2: Of 1810 true rows, 485 are decided by running code, a script or git, and 1325 by reading the deciding line of code or configuration; the latter show that the code says what the sentence says, not that a run was observed.
- D6.M2: Redispatched items outside the 68 files of this round's scope were not measured (all of the en.json, de.json, sv.json, card, docs and product-source items, and the governance files that did not change).

## Leads

- `dev/audit/config/objective.json` (owner_criteria): lists D7 beside the four criteria files CLAUDE.md names; the seat that owns the file can say which of the two is intended
- `tools/audit/seat/cloud_dispatch.py` (reviewer prompt): the prompt text on pending-ci drafts says a RED head refuses the draft; cloud_relay.sh holds it first and refuses only after HPO_RELAY_PENDING_RED_SECS
- `.github/CODEOWNERS` (tools/audit/briefs): still names the directory tools/audit/briefs, which no longer exists
- `dev/audit/harnesses/h9_basin_coverage.py` (module docstring): states 51 sweep scenarios; sweep_combinations() yields 54

## Exposure

D6 reads the documents of its cells, which carry programme history (HANDOVER.md, RULINGS.md, the rosters they cite) and citations of earlier findings. One row's command runs the bug-class fold check, which reads the class register. Two directory listings of an earlier round's evidence folder were made; no report, verdict or finding was read. No GitHub read, no network.

## Harnesses

- `dev/audit/rounds/round12/D6/s5/replay.py`
- `dev/audit/rounds/round12/D6/s5/stale_rows.py`
- `dev/audit/rounds/round12/D6/s5/run_all.sh`
- `dev/audit/rounds/round12/D6/s5/probes/arch_probe.py`
- `dev/audit/rounds/round12/D6/s5/probes/arch_expected.py`
- `dev/audit/rounds/round12/D6/s5/probes/logic_stmts.py`
- `dev/audit/rounds/round12/D6/s5/probes/corpus_delta.py`
- `dev/audit/rounds/round12/D6/s5/probes/version_arrow.mjs`
