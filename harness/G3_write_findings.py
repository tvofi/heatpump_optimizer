import json, sys
S = sys.argv[1]
f1 = dict(
    id="TBD", dimension="D11",
    claim=("Two wired refusing instruments, tmp_paths.py --check and ref_privacy.py --check, carry a --self-test "
           "that never asserts the CLI's refusal exit status: with the final `return 1 if ...` replaced by "
           "`return 0` the self-test stays green, and the --check that runs right after it in the same CI step "
           "(and in prepr.sh) prints REFUSE yet exits 0, so the step goes green on a planted violation. The control "
           "cannot fire for the refusal it exists to keep alive. bare_array.py and shell_hazard.py, the same --check "
           "shape, do pin it (their self-test drives --check and asserts rc 1) and go red under the same edit."),
    evidence=("tools/audit/seat/tmp_paths.py:374 (`return 1 if bad or stale else 0`; self_test at :263 never calls "
              "main); tools/audit/seat/ref_privacy.py:662 (check(): `return 1 if bad else 0`; self_test at :806); "
              ".github/workflows/governance.yml:836-842 (step temp-or-machine-path: --self-test then --check) and "
              ":861-867 (step push-names-the-host); tools/pr/prepr.sh:294 and :4956-4957; contrast "
              "tools/audit/seat/bare_array.py:400 and shell_hazard.py:258, whose self-tests assert --check rc 1"),
    harness=(f"MODE=null bash {S}/harness/G3_1.sh; MODE=mutant bash {S}/harness/G3_1.sh   "
             "# from a baseline tree root; throwaway worktree, two plants committed locally, nothing pushed"),
    metric=("RESULT tmp_paths_refusal_broken_selftest_green and ref_privacy_refusal_broken_selftest_green "
            "(1 = refusal exit removed, planted violation passes --check, self-test still rc 0)"),
    perturbation=("baseline (MODE=null): 'RESULT mode=null tmp_paths_selftest_rc=0 ref_privacy_selftest_rc=0 "
                  "tmp_paths_check_on_plant_rc=1 ref_privacy_check_on_plant_rc=1', both metrics =0; refusal exit "
                  "replaced by `return 0` (MODE=mutant): 'RESULT mode=mutant tmp_paths_selftest_rc=0 "
                  "ref_privacy_selftest_rc=0 tmp_paths_check_on_plant_rc=0 ref_privacy_check_on_plant_rc=0', both =1"),
    null_control=("The same edit to bare_array.py (`sys.exit(1 if hits else 0)` -> `sys.exit(0)`) and to "
                  "shell_hazard.py turns their self-tests red (bare_array: 2 FAIL '--check prints each site ... rc 1'; "
                  "shell_hazard: 1 FAIL), so the probe tells a self-test that pins the exit from one that does not. "
                  "Unmutated, both checks refuse the plants with rc=1."),
    severity="medium",
    owning_seam="tools/audit/seat/tmp_paths.py and tools/audit/seat/ref_privacy.py self-tests",
    fix=("Add to each self-test one case that runs main(['--check','--ref',<throwaway commit with a planted "
         "violation>]) and asserts rc 1 (rc 0 on its null), as bare_array.py's self-test does."))
f2 = dict(
    id="TBD", dimension="D11",
    claim=("merge_pr.sh's live-head refusal (`HEAD MOVED`, exit 1 before the verdict comment, approval and merge) "
           "has no case in merge_pr.sh --self-test: making the guard a no-op leaves all 54 checks green. The merge "
           "itself stays head-pinned by `gh pr merge --match-head-commit`, so what goes uncovered is the early stop "
           "before the verdict comment and approval are posted at a stale head."),
    evidence=("tools/audit/seat/merge_pr.sh:519 (`[ \"$live\" = \"$S\" ] || { echo \"HEAD MOVED: $live\"; exit 1; }`); "
              "the self-test's fake gh at :380 answers every headRefOid read with FAKE_SHA, the pinned head, so no "
              "fixture presents a moved head; :560 is the --match-head-commit backstop; wired at governance.yml:1164 "
              "(step pr-merger)"),
    harness=f"for m in null mutant control; do MODE=$m bash {S}/harness/G3_2.sh; done   # from a baseline tree root",
    metric="RESULT merge_pr_selftest_rc per mode (the mutant would read 1 if the guard had a control)",
    perturbation=("null: 'RESULT mode=null merge_pr_selftest_rc=0 merge_pr self-test: 54 checks, 0 failed'; guard "
                  "removed (mutant): 'RESULT mode=mutant merge_pr_selftest_rc=0 merge_pr self-test: 54 checks, 0 "
                  "failed' (unchanged: this is the defect); the stage refusal at :554 removed instead (control): "
                  "'RESULT mode=control merge_pr_selftest_rc=1 merge_pr self-test: 54 checks, 3 failed'"),
    null_control=("MODE=control shows that the probe and the self-test go red (3 failed) when the neighbouring refusal "
                  "at :554 is removed; MODE=null applies nothing and reads 0 failed."),
    severity="low",
    owning_seam="tools/audit/seat/merge_pr.sh self-test",
    fix=("Add a fixture in which the fake gh answers headRefOid with another sha; assert exit 1, 'HEAD MOVED', and no "
         "comment, approval or merge call in the gh log."))
with open(f"{S}/out/G3.findings.jsonl", "w") as f:
    for x in (f1, f2):
        f.write(json.dumps(x) + "\n")
print("wrote 2")
