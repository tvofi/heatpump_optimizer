# RESULT: eval-regret-installs-f-0eccfb37-r-gate

head=0eccfb377e2cdc5733d5462735bac680ea743da0
target=0eccfb377e2cdc5733d5462735bac680ea743da0
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=9ff4cfb0bfdb73222d845578629cd930ba39e21e

fold_ledger check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (0 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=1 (39 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (2 s, logs/005.log)
closure no-copies rc=0 (19 s, logs/006.log)
policy_lint rc=0 (78 s, logs/007.log)
structure rc=0 (66 s, logs/008.log)
class_ratchet rc=0 (102 s, logs/009.log)
run.sh: NOT RUN to its end yet: running for 30 min, last line: [20:41:02] ok     node tests/card_drift.mjs origin/main (13s)
features: NOT RUN
features_actuation: NOT RUN
features_cycle: NOT RUN
features_dhw: NOT RUN
features_inputs: NOT RUN
features_model: NOT RUN
features_plan: NOT RUN
features_surface: NOT RUN
entities: NOT RUN
guard_pins: NOT RUN
wave-script rc=1 (5 of 5 steps)

    the last lines:
    | agreement_py restore: 29 closure file(s), 29 covered by the wave-script restore list, 0 missing
    |   pair rule-frontmatter-paths: 2 readers, 17 items, 0 divergent
    |   pair finding-class-id: 3 readers, 97 items, 0 divergent
    |   pair finder-report-form: 2 readers, 284 items, 0 divergent
    |   pair merge-subject-pr: 4 readers, 2606 items, 0 divergent
    |   merge-subject guard: 1854 first-parent commit(s) past 07a09406a, 101 merge call(s) in 13 file(s)
    |   pair dead-member-liveness: 2 readers, 218 items, 0 divergent
    |   pair governance-workflow-jobs: 2 readers, 58 items, 0 divergent
    |   pair budget-raise: 2 readers, 88 items, 0 divergent
    |   pair entity-names: 2 readers, 189 items, 0 divergent
    |   pair attribution: 2 readers, 484 items, 0 divergent
    |   pair raise-justification: 2 readers, 54 items, 0 divergent
    |   pair stored-figure-block: 2 readers, 43 items, 0 divergent
    |   discovery: 931 governance code files, 3248 distinct grammars, 54 shared by two or more files
    |   REFUSED       merge-subject-pr 484125722 "Merge #4914's closure recording at 03bf6dfc into batch A": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr a0fcecb38 "Merge main 4230235a into batch A (one merge base for GitHub)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 324ee832a "Merge #4913 at 7b9f96e9 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 3699c3cea "Merge #4911 at e5f718e3 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 98d2c7e5b "Merge entry-config-F at 12d93629 (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr ea15492f1 "Merge harn-d15 at a9e1556f (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 55e8f363e "Merge #4909 at 30cde02f (stacked)": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr ab86d4493 "Merge #4914's head 3fc2b8a5 (with #4908's da253ec1) into fix/r12-fix-learners-admission-f": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the r
    |   REFUSED       merge-subject-pr a95507900 "Merge main b3809bfe into fix/r12-fix-learners-admission-f": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr 197f4dc99 "Merge #4859's reviewed head c8e0dd05 into #4843": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr c20371f81 "Merge origin/main 7e94959a into #4843's live head": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    |   REFUSED       merge-subject-pr c0d43e053 "Merge remote-tracking branch 'origin/main' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers mus
    |   REFUSED       merge-subject-pr b4f56f84b "Merge commit '3fd246fc14627ede8b3a34258e12caf61a5e0e81' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so th
    |   REFUSED       merge-subject-pr 3a00e18d3 "Merge commit 'ff06048a55153aa50f2aebd67a982549881bd92b' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so th
    |   REFUSED       merge-subject-pr 74a9878f5 "Merge remote-tracking branch 'origin/main' into fix/r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers mus
    |   REFUSED       merge-subject-pr 9b0415ef2 "Merge origin/main (241d4b36b1) into r12-seam-learners-admission": a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it
    | RESULT divergent=0 unregistered=0 dead=0 refused=16 seconds=24.3
    | AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: wave-script: Refuse two readers of one concept that disagree rc=1: AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered
VERDICT: INCOMPLETE
