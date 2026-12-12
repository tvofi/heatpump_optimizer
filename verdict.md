Fix review: merge cf54d96f0b464049305c8be6a9a2b13a5ddd4bad

bus-nonce: 14ae0c31f30aff32fad62547fb54b949
pending-ci: gate, tests / arch-instrument, tests / browser, tests / closures, tests / coverage, tests / fast (3.14), tests / mutation, tests / typing

## Scope

Round 4 of this PR's review. It is a later round over the reviewed head 381e25c576ce7464eea61e22bcebd11911d0e500, so its scope is the delta (fix-review.md step 12). The packet's `## Review scope` line reads `delta`.

The branch's own commits in the delta:
- 4316dcabb1 and 038ad8f9c3: they rewrite `options.step.grid_connection.data_description.peak_guard_enabled` in `translations/da.json`, `fi.json` and `nb.json`, and add one check per catalogue to `tests/entities.py`.
- 8a5ffd340b: re-records `tests/closures.json`, adding da, fi and nb to a closure.
- c88121798f: re-adds the `config_flow` claim under `claims-for: 10.4.0`, after the v10.4.0 stamp cleared the claim file.

The other commits in the delta are two merges of main (e3bfb10651, dcc69ab99c).

The PR's own production lines in `power_guard.py`, `coordinator.py`, `config_flow.py`, `strings.json` and `translations/en.json` are the same at both heads (ev/prod_own_lines_compare.txt). The delta's only production change of the PR's own is the da, fi and nb text. That text is the repair the previous block asked for, so nothing widens the scope.

## Findings

- Friction: `review_packet.py` refuses with `head-ready ... classify unreadable`, because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads the head over REST and was used instead. Carry: dismissed: known cloud-session instrument noise, recorded in the previous round; no change owed by this PR

## Evidence

- RESULT previous block resolved: line 1501 of da, fi and nb now carries the en text's meaning, which I read in each language:
  - each lever is named with the condition it acts under: hot water "when the plan heats water", and the curve nudge when a heat-curve output (ECL110 topic or heat-curve entity) is configured;
  - the text adds the sentence "offered only where at least one of the two exists";
  - the power-meter and comfort-floor sentence is kept.
- RESULT the previous verdict's one finding (Friction, dismissed) owes nothing.
- RESULT new check, mutation: in a worktree at the head, I reverted only da.json's `peak_guard_enabled` line to its text at 381e25c576 (ev/mutant_da_line.diff).
  - With the mutant, `tests/entities.py` prints `FAIL da: the peak guard's description states each lever's condition` (ev/entities_mutant_da_line.txt).
  - At the head, all seven catalogues pass that check (strings, da, de, en, fi, nb, sv: ev/entities_head.txt).
  - That run of entities.py was cut by my own 230 s timeout, after the peak-guard checks had run. The rest of the script is CI's.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT claims:
  - The three-dot diff moves one fixture, `tests/golden/config_flow.json`, which is claimed by the `config_flow` line under `claims-for: 10.4.0`. `VERSION` is 10.4.0 (ev/claims_threedot.diff).
  - `golden.py --only config_flow` prints `ALL 1 GOLDEN SCENARIOS UNCHANGED` (ev/golden_config_flow.txt).
  - `env_drift.py` (the five sensitive fixtures) prints `NO UNCLAIMED DRIFT` and `NO STALE FIXTURE` (ev/env_drift_check.txt). I did not run `--all`: that check is CI's.
- RESULT VERSION, manifest version and RELEASE_NOTES.md heading: the three-dot diff over them is empty (ev/version_untouched.txt).
- RESULT merge: `git merge-tree --write-tree origin/main cf54d96f0b` exits 0 at origin/main dc0facbae7, which is the head's own merge base (ev/merge_tree.txt).
- RESULT head: the PR API reports head cf54d96f0b464049305c8be6a9a2b13a5ddd4bad (ev/HEAD.txt).
- RESULT D12: the delta is option text only and reaches no new axis. The previous rounds' matrix stands for the unchanged production lines.
- Not re-run this round: the previous round's mutants, the finder's harness and the kernels results. Their production lines are byte-identical to the reviewed head.
- RESULT CI: classify polled every 64 s from 13:06 to 13:37 UTC and printed `WAIT cf54d96f0b464049305c8be6a9a2b13a5ddd4bad pending: gate red: none` (rc 3) each time.
  - The required runs above were still queued or in progress at 13:35 (ev/checks_snapshot2.txt).
  - One `gate` run, job 150643472152, failed. It was triggered by a body edit and printed `FAIL run(s) [48976101307] at this head are still being judged; their gate decides`. That run defers to the main run; it is not a verdict on the head.
  - No owed red has concluded at this head (ev/owed.txt holds the set).
