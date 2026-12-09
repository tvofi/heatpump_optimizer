Fix review: merge 164d4add7ea7b23fc68609fd19af581cd69d24ef

bus-nonce: a7d50d5e898662cab95e27c259dd46be

## Scope

This round reviews the delta over the reviewed head 17af7d56e295170cae2886b0f6f85b010d432be3. Earlier rounds reviewed d69e6f18 and then 17af7d56, so this is at least the third. Every delta so far has been a main merge, and none has been a re-cut. `review_carry.py 17af7d56 164d4add` printed `FRESH-REVIEW`, because 1b44213b9 hand-resolves conflicts and is not the automatic merge of its parents. The delta is 1b44213b9, which merges origin/main 53a7d0b2c4 into 17af7d56, and 164d4add7, which merges 1b44213b9 into 17af7d56 and adds nothing of its own (`git diff --stat 1b44213b 164d4add` is empty). I re-ran the conflicted merge (`git merge-tree --write-tree 17af7d56 53a7d0b2`, which exited 1) and diffed its tree against 1b44213b9. That diff is the hand resolution, and it touches three files:
- `pump_arbiter.py` `_below_plan`: only the docstring conflicted, and main's wording was kept. The function body is main's own.
- `coordinator.py`: main's doubled blank line was dropped and the single one kept, so the change is whitespace only.
- `tests/features_actuation.py`: the head's resume check and main's resume check are both kept. The head's dict was renamed `_nh_resume_q` because main's helper function now uses the name `_nh_resume`.

Main's #4136 brought in this pull request's fix commits (for example 36851e27d4, 873dfd0b28 and 021356b75a, each an ancestor of 53a7d0b2). As a result, the PR's own three-dot diff at this head is only five files: `coordinator.py` (minus one blank line), `features_actuation.py` (one check), `structure_budgets.json` (three metrics down by one), `closures.json` (one timing) and `dev/programme/delivery/4120.md`. The body's Head section states exactly this. I did not widen the review: the only production change in the delta is a blank line, and it puts no reviewed behaviour at risk.

## Evidence

- RESULT ci: `merge_train.py classify 164d4add --pr 4120` printed `GREEN 164d4add7ea7b23fc68609fd19af581cd69d24ef pending: none red: none` with rc 0 (`ev/classify.txt`). The REST head is 164d4add, the state is open. review_packet refused `head-ready` only because it reads the head over GraphQL, which this session cannot reach. classify read the head over REST. The packet's digest lists two failures, `tests / replay` and `tests / nightly-status`. Neither is in the `owed-reds` set (`ev/owed_reds.txt`), so neither is owed an answer.
- RESULT merge: `git merge-tree --write-tree origin/main 164d4add` (origin/main ebc8858f69) exited 0 (`ev/merge_tree.txt`).
- RESULT tests at head: `features_actuation.py` printed `ALL 117 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/features_actuation.log`), and `tests/structure.py` printed `STRUCTURE RATCHET PASSED` (`ev/structure.txt`).
- RESULT mutation (`ev/mut.sh`, `ev/mutants.log`): I ran 3 hand mutants over the production lines the added check rests on, and all 3 were KILLED.
  - `below_plan_no_roomk` (drops `+ room_k`) failed the head's check, where cell `indoor 21.2` read `(None, None)`, and main's check.
  - `below_plan_unknown_false` (an unknown room counts as above plan) failed both checks, where cell `absent, no quorum` read `(None, None)`.
  - `room_c_standin` (the stand-in read as measured) failed main's check, where `floor, absent, no quorum` read `RELEASE_ROOM`. The head's check alone does not kill it, but the file kills it.
  - I restored each mutant, and `git status` was clean afterwards.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`). The only production line in the diff is a removed blank line.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_actuation.txt`).
- RESULT budgets: `class_excess_loc` 16929 -> 16928, `max_class_loc` 7588 -> 7587 and `module_excess_loc` 21479 -> 21478 each move down by one, and the removed blank line inside the coordinator class accounts for that one line. Nothing is raised.
- RESULT D12: the delta reaches no new axis. The added check's resume cells (indoor 22, indoor 21.2, absent with a warm quorum, absent with no quorum, each with resume False and True) were enumerated in the previous round, and each still passes. The delta touches no golden or claim file, so the null control is unchanged.
- RESULT VERSION, the manifest version and the RELEASE_NOTES.md heading are untouched by the three-dot diff.
- RESULT previous verdict: its one note asked for `pump_arbiter.py` to join the R11-D12-no-indoor-learners group's scope for `_report_write`'s `target_demand`. That group's #4136 has merged, and at this head `_report_write` reads `inp.room_c()`, with the comment "a stand-in house is no demand" (`pump_arbiter.py:1698`). The note is settled.
- RESULT figures: the body says "the merged tree differs from origin/main only in" five paths. `git diff --stat 53a7d0b2 164d4add` lists those five and nothing else, and its "one blank line" and "one timing" match.
