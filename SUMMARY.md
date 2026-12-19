STATUS: FINAL

D11 slice 1 of 3 — seat D11-s1, step M1 (mechanism inventory), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.

## Items covered
Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --seat D11-s1` -> universe=1719 examined=1719 not_reached=0.
Split into five groups (items/G*.items.tsv, one row per cell: path, class, note): G1 .github + tools/ci + tests gate + hooks + root files (132, plus 3 rows for the live rulesets); G2 tools/policy + tools/plan + rules/skills/workflows + CLAUDE.md/AGENTS.md + dev/governance (247); G3 tools/audit/seat (303); G4 other tools/ (217); G5 dev/audit + dev/programme + dev/README.md (820).
Classes per group: G1 control=4; G1 data=34; G1 instrument=56; G1 mechanism=35; G1 prose=6; G2 control=105; G2 data=14; G2 instrument=16; G2 mechanism=17; G2 prose=95; G3 control=18; G3 data=17; G3 evidence=9; G3 instrument=73; G3 mechanism=45; G3 prose=141; G4 control=133; G4 data=8; G4 evidence=2; G4 instrument=53; G4 mechanism=19; G4 prose=2; G5 data=17; G5 evidence=324; G5 instrument=475; G5 prose=4

## Findings: 10 (medium 5, low 3, high 2)

- D11-k1-1 [high] .github/CODEOWNERS tests/ block + dev/audit/rounds/round6/D11/fix/codeowners_gap.py surface rule (the ratchet graders tests/run.sh executes): Property: a ratchet grader that tests/run.sh executes in the required `tests / fast` job runs from the pull request's own copy and matches no CODEOWNERS owner pattern, so a pull request can loosen what the grader counts and merge with no owner review, while the same loosening written as a cap raise 
- D11-k1-2 [medium] tools/policy/counts.mjs liveRequiredContexts/requiredContextsDrift + tools/policy/fixtures/required-contexts.json (the live-ruleset control): Property: two of the three live rulesets on this repository have no control in the tree. main-protect 22628467 refuses deletion and non-fast-forward of main; release-tags-protect 23937752 refuses creation, update and deletion of v* tags. Neither has a self-test, and no drift comparison covers either
- D11-k1-3 [high] .github/CODEOWNERS vs CLAUDE.md policy scope (no mechanism joins them): CLAUDE.md states that every file it names except dev/programme/HANDOVER.md is policy, and that the owner's approval of a change to any of it is 'the owner's approving GitHub review, which main-protect-checks's code-owner rule requires'. It names COMMON.md (the finder's contract) in its role-contract
- D11-k1-4 [medium] tools/policy/policy_lint_mutants.mjs jobs() enumeration vs policy_lint.mjs CHECKS registry: policy_lint_mutants.mjs is the stated positive control for every policy_lint.mjs check class and prints 'MUTANTS ok: every check this clone could drive turns the acceptance red when it is emptied', but it only enumerates CORPUS_CHECK_NAMES and LOOP_CHECK_NAMES. Three of the 19 classes `policy_lint.m
- D11-k1-5 [medium] tools/audit/seat/tmp_paths.py and tools/audit/seat/ref_privacy.py self-tests: Two wired refusing instruments, tmp_paths.py --check and ref_privacy.py --check, carry a --self-test that never asserts the CLI's refusal exit status: with the final `return 1 if ...` replaced by `return 0` the self-test stays green, and the --check that runs right after it in the same CI step (and 
- D11-k1-6 [low] tools/audit/seat/merge_pr.sh self-test: merge_pr.sh's live-head refusal (`HEAD MOVED`, exit 1 before the verdict comment, approval and merge) has no case in merge_pr.sh --self-test: making the guard a no-op leaves all 54 checks green. The merge itself stays head-pinned by `gh pr merge --match-head-commit`, so what goes uncovered is the ea
- D11-k1-7 [medium] tools/release/stamp.py self_test (release path): tools/release/stamp.py's control (--self-test) drives only the pure refusal predicates; 20 of the 27 'raise Refuse(' statements, including every refusal raised in main() -- CLAUDE.md rule 4's 'notes omitting any merged PR' call site among them -- can be deleted with the self-test still green. The on
- D11-k1-8 [medium] tools/pr/app_push.sh self-test: app_push.sh's refusal to push main (app_push.sh:422) has no live control: its self-test arm 'REFUSE: pushing main is not this tool's job' asserts only exit status 1, and with the refusal deleted the case still exits 1 on a different refusal -- the stub gh answers 'exit 9' to any query other than fix
- D11-k1-9 [low] tools/pr/approve_held_runs.sh, tools/pr/app_comment.sh self-tests: The App-identity shell tools' self-tests leave most of their 'die' refusals uncontrolled: one-at-a-time neutralisation ('die "' -> 'true "') leaves approve_held_runs.sh's self-test green for 5 of 10 refusals and app_comment.sh's for 19 of 23. Most survivors are masked by a later fail-closed exit (ap
- D11-k1-10 [low] tools/pr/dependabot_merge.py self_test: dependabot_merge.py's CLI refusal of an empty changed-path list (main(), :107-109) is outside its self-test, which calls decide()/owned() directly and never main(). Deleted, 'owned' on an empty list exits 0 with empty stdout, which dependabot-automerge.yml reads as 'nothing code-owned' and sets appr

Every finding's harness was run at both readings by its sub-seat (quoted in `perturbation`). The lead seat re-ran 3 independently at baseline and got the same readings: D11-k1 G1 grader owner-gate (G1_1.sh: brg refuses a cap raise=1, a grader loosening=0, grader owner-gated=0), G2 COMMON.md unowned (G2_3.py: unowned_policy_files=1), and G4 dependabot empty list (G4_4.sh: killed=0). Harnesses are in harness/.

## Non-findings examined
Per group in items/G*.nonfindings.md. In brief:
- gate.py refuses each required job as failure, skipped, cancelled, timed_out, in_progress or absent: 0 of 324 cells pass, and the review-run arm 0 of 51.
- The hook self-test step, rules_sync --check, budget_raise_gate, brief_lint and the policy_lint acceptance each went red under a hand perturbation.
- 110 of 110 seat self-tests pass; `selftest_wiring.py --check` reports 174 of 174 wired; merge_train caught all 3 perturbations.
- stamp.py rule 4, prepr.sh's version and three-dot checks, and app_push.sh's prepr and dirty-tree refusals each went red under a hand perturbation.
- owner_only_channel.py reports arms=48 failed=0. harness_headers.py: all 112 checks passed when re-run at 1500 s.
Not raised: dismiss_stale_reviews_on_push=false on main-protect-checks, which the tree records as refused by the owner in round 9. instrument-self-tests not gating (gate.py MACHINERY_JOBS) is recorded as an owner ruling (context only).

## Coverage gaps
- Ruleset bypass_actors cannot be read with this token, on all rulesets. No live write probe was made, per the brief.
- tests/entities.py hit the 1500 s timeout at load ~10 (3261 ok lines; its FAIL lines are its own planted-mutant arms). The verdict is provisional.
- tests/mutation_table.py was not run. policy_lint_envmatrix.mjs gave no output in 900 s at load 12-30.
- G2 sampled, rather than read claim by claim, the roles, dimension and decision prose for obligations claimed as enforced. CLAUDE.md claims owned by mechanisms outside G2 were left to G1 and G4.
- G4 did not hand-mutate every green control and did not sweep worktree_gc.sh. Details in items/G4.gaps.txt.
- tests/hastub/** (38) was classified mechanically as stub instruments. dev/audit/harnesses (475) were classified mechanically as measurement instruments; the 2 that a workflow executes were run.
- Wall times are provisional: the box was shared, at load 4-30.

## Owner-only
Security/privacy matters: 2 sub-seat(s) recorded one each, kept local and unpushed; count only.

## Incident (no remote effect)
A sub-seat wrote a file through an unquoted shell heredoc, and the shell ran two backtick spans from the text as `gh pr merge` commands. Both failed on argument parsing before any request reached GitHub. Nothing was merged, pushed or commented.
