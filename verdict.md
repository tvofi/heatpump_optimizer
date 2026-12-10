Fix review: merge ffd46c1c9b68f01ca34606e6df4ce89300508336

bus-nonce: 926e0b2e29133a32d71d762275501192
pending-ci: gate

## Evidence

Round 2, delta round over the reviewed head e9eec3488b7c083f0fdf8bdd520a486bad69feb7 (previous verdict: merge, pending-ci: gate). The roles diff to origin/main is empty, so the role pack is current.

- RESULT delta: e9eec3488..ffd46c1c9 is one commit, a git-resolved merge of origin/main 6ece58f66e (#4067). review_carry.py prints CARRY (ev/review_carry.txt). The PR's own diff, git diff <merge-base>...<head>, is byte-identical at both heads: sha256 9ab9379c… for 025e1231…e9eec34 and for 6ece58f6…ffd46c1 (ev/own_diff_identity.txt). The merge brings in main's custom_components/ ledger and wood-cost changes. Those touch none of the 11 paths this PR changes (tools/audit/seat/*, dev/audit/harnesses/r10_plan_page_mutants.py, dev/programme/delivery/4220.md), and these instruments never import them, so the review is not widened.
- RESULT merge-tree: git merge-tree --write-tree origin/main ffd46c1c9 exits 0; the head is at origin/main (merge base = origin/main 6ece58f66e) (ev/merge_tree.txt).
- RESULT vacuous-probe at head: VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- RESULT previous findings: the one residual (sg-copy, an equivalent mutant) was dismissed with its route; nothing in it is reopened, because the own diff is unchanged. The two stale-doc notes stand unchanged and are restated below.
- RESULT figures: every figure the previous round re-derived came from the own diff, which is unchanged, so they carry; I did not re-take them.
- Note: stale-doc: tools/audit/seat/sweep_template.md:55 still documents `accept [until=<ISO>]` without value= (carried from round 1, unchanged).
- Note: stale-doc: tools/audit/seat/plan_page.py:40's docstring still names resume.stage in replan.LIVE_STAGES; at head the row is live by plan.groups[g].live (carried from round 1, unchanged).
- RESULT CI: merge_train.py classify printed `WAIT ffd46c1c9b68f01ca34606e6df4ce89300508336 pending: gate red: none` at every poll from 08:34 to 09:02 UTC (ev/classify.log), so this verdict carries pending-ci: gate. No context in the owed-reds set is red at this head (ev/check_runs.txt).
