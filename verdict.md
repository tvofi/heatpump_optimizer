Fix review: merge e5338054d1d129c96a74e6f4cde4f2426ac08207

bus-nonce: rev4039-1796256443
pending-ci: gate

Round: first (review scope full, no prior reviewed head).

## Findings

none

## Evidence

- RESULT: head measured is e5338054d1d129c96a74e6f4cde4f2426ac08207 (the body's head; its own diff over 7404b9d346 is only `dev/programme/delivery/4039.md`). Merge base 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c; `git diff <base>...origin/main -- dev/governance/roles/` empty.
- RESULT: `git merge-tree --write-tree origin/main e5338054d1d1` exits 0, no conflict (ev/merge_tree.txt).
- RESULT: VERSION, the manifest version, RELEASE_NOTES.md, tests/golden and both claim files untouched in the three-dot diff; no fixture moved, so env_drift has nothing to compare.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: `ALL 2855 ENTITY CHECKS PASSED`, the four new checks ok (ev/entities_head_tail.txt). The base count 2851 was not re-run here; 2855 less the four added checks agrees with it.
- RESULT: mutation proof, my own nine mutants on the head, each run through the full tests/entities.py up to the four new checks (ev/mutants.py, ev/runmut.sh, ev/mutants_e5338054d1d1.txt): all 9 KILLED. Sort key ignores the record and `measured()` ignores `old`: both fail the --drain ordering check. Record keeps pinned or edited rows, record adds a survivor whose line changed, re-apply rewrites the run, and `drain_survived` counts timeouts and kills: each fails the record check. Write set refuses the record, and push set admits deleting it: both fail the write-grant check. nightly.yml stops staging the record: fails the wiring check. Each failed only its own check.
- RESULT: the body's figures re-derived with its committed harness, rebuilt from the 20 scheduled Nightly runs' `mutation-ledger (K)` job logs (11-13 to 12-02; 46089932383 has no DRAIN SHARD header, so 19 nights): REPEATS 240 of 1264 (19.0%). Last two nights: 11 of 29 and 18 of 62 repeats of any earlier night, with 0 of the single prior night's. 0 unmapped rows; every self-pair control holds. `--tree` at head and base, seed 46784374957, cap 320: 1115 unpinned sites and 379 recorded-survivor anchors. Without the record, 152 of 320 drawn sites are recorded survivors; with it, 0. The no-record slice hash is 2d454179b2b3 at both ends (null control). All of these equal the body's (ev/survivor_repeats_head_base.txt, ev/nightly_runs.txt).
- RESULT: the harness `dev/audit/harnesses/survivor_repeats.py` is the fixer's own instrument, committed in this PR. The packet names no finder's harness: this is an owner-ordered instrument change, not a finding with a finder.
- RESULT: class enumeration has one seam. The body quantifies over `drain_pool`'s ordering and the writer's grant, and the diff changes both checkers (`drain_write_set_problems`, `drain_push_problems`), the measuring half (`write_drain`, `merge_pin_shards`), both `drain_pool` calls in `main` and the push step. I found no other reader or writer of the drain grant.
- RESULT: the edge where an anchor holds sites with different `old` texts (one row per anchor could defer a whole anchor after one of its lines is edited) is empty at the head: 0 of 1018 unpinned anchors have more than one distinct `old` text (89 have more than one site).
- RESULT: the push job does `git fetch` and `git reset --hard origin/main` before each try, then re-applies. `record_survivors` reads the inventory after `apply_drained`, because `load_budgets` re-reads the killed_by rows from disk. It runs only on a `DRAIN_QUIET` status and before `drain_write_set_problems`.
- RESULT: step 14. The `tests/closures.json` line and the `INERT` entry are each earned by a new tracked file (the harness and the record). No budget file or archscore calibration moved; the body's archscore is dS +0.0000 NULL.
- RESULT: decision 0011's write set is amended (dev/governance/decisions/0011-app-authored-identity.md). That is policy, merged only on the owner's approving code-owner review; the body says so.
- RESULT: live checks at the head when this was written (ev/checks_e5338054d1d1.txt): classify `WAIT ... pending: gate red: none` for about 30 min. Completed required contexts are green: arch-score, budget-raise-gate, codeql x3, governance env-matrix, policy-docs and wave-script, hassfest, tests/briefs, closure-scope and mutation, and validate-hacs. Several tests/* jobs and governance/instrument-self-tests were still queued or in progress. `tests / nightly-status` is red, but it is not in `merge_train.py owed-reds`, so no answer is owed. `tests / mutation` green: the diff writes no production line, so the hand mutants above are the proof.
- RESULT: Red checks: no owed red at the head.
