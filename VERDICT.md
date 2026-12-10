Fix review: merge 98cda1878d1aae83ce678d2a659950a75e9a416e

bus-nonce: 04591851728d81f4866f298d859e3b0d
pending-ci: gate

## Evidence

Round 3. This is a delta round over the reviewed head ffd46c1c9b68f01ca34606e6df4ce89300508336, whose verdict was merge with pending-ci: gate. The roles diff to origin/main is empty, so the role pack is current. No path under custom_components/, www/, VERSION, RELEASE_NOTES.md or tests/golden is touched (ev/prod_paths.txt), so the D12 matrix, the kernel sweep and env_drift are not reached.

- RESULT delta: ffd46c1c9b..98cda1878d is the commit 937ec3b771 plus a merge of it. Together they change one line, the (4b) plan-beat sentence of tools/audit/seat/sweep_template.md: a bare `git ls-remote` becomes `git -C {{orch_checkout}} ls-remote --heads origin` (ev/delta.diff, ev/delta_stat.txt). review_carry.py prints FRESH-REVIEW (ev/review_carry.txt), so this round reviews that delta. The delta is not under custom_components/, so the review is not widened.
- RESULT delta matches code: beat_jobs.plan_evidence (tools/audit/seat/beat_jobs.py:502-503) runs `git -C <repo> ls-remote --heads origin`, which the line now cites.
- RESULT self-tests at head (ev/selftests_delta.txt): sweep_render --self-test gives 39 checks, 0 failed, and policy_reread_check --self-test gives 15 checks, 0 failed. Both match the body's Red checks figures.
- RESULT delta mutant (ev/delta_mutant.txt): with the line reverted to the bare `git ls-remote`, sweep_render --self-test fails "the tracked template renders from a complete overlay" with `Refused: git-cwd: rendered line 15 runs git without -C`. That is the red the body names. Restored afterwards; the worktree is clean.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 98cda1878d` exits 0. The merge base is origin/main 6ece58f66e (ev/merge_tree.txt).
- RESULT vacuous-probe at head: VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- RESULT previous rounds: round 1 re-derived the mutation proof, the replay, the self-test counts and the sibling greps on the own diff. The only change to the own diff since then is this one template line, so those results carry and I did not re-take them. The round-1 residual sg-copy stays dismissed as an equivalent mutant.
- RESULT red checks: the body answers `governance / instrument-self-tests` (introduced at ffd46c1c9b, repaired at 937ec3b771) with a cheaper detector named, state (b) and a dismissed carry. That trigger is answered. instrument-self-tests is not in the owed-reds set (ev/owed_reds.txt).
- Note: stale-doc: tools/audit/seat/sweep_template.md:55 (the gantt_acks row) still documents `accept [until=<ISO>]` without value=. Carried unchanged from rounds 1 and 2.
- Note: stale-doc: tools/audit/seat/plan_page.py:40's docstring still names resume.stage in replan.LIVE_STAGES. At head, a row is live by plan.groups[g].live. Carried unchanged from rounds 1 and 2.
- RESULT CI: merge_train.py classify printed `WAIT 98cda1878d1aae83ce678d2a659950a75e9a416e pending: gate red: none` at every poll from 10:37 to 11:05 UTC (ev/classify.log), so this verdict carries pending-ci: gate. The head is still 98cda1878d at re-read, and no check run on it has concluded failure (ev/check_runs.txt).

## Findings

none

## Friction

none
