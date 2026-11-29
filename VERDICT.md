Fix review: merge 79be125908bce086803f3f151570bc8426419609

bus-nonce: 4d7569ac51ba43ea90a31bc88d6fc84b
pending-ci: gate

## Summary

Round 1 (first review, scope full). The head 79be125908bce086803f3f151570bc8426419609 is the merge of `79d4057c1e` onto `e8ceb243c2`, and it differs from `79d4057c1e` only by `dev/programme/delivery/3954.md` (the delivery row). The diff changes no `custom_components/` file and no actuator path. `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. It moves no golden or claim file and no `*_budgets.json`.

## Evidence

- RESULT mutation (policy_lint `carriedHead`): I extracted `tests/entities.py`'s `_recarry_head_fixture` into a standalone driver (`ev/recarry_fixture_driver.py.txt`, built by this reviewer and not the finder's; the function bodies are copied verbatim from the head). At the head, the contract rc and the review_carry rc match the wanted value on all five arms: clean 0/0, unpushed 0/0, hand 1/1, own_commit 1/1, names_main 1/1. The mutant arm is contract rc 1 (`ev/recarry_fixture_head.txt`).
- RESULT mutant m1, the body's own mutant (`carriedHead(...)` replaced by `{ why: "mutant" }`): the clean and unpushed arms go to contract rc 1 where review_carry gives 0, so the entities agreement check fails. Killed (`ev/recarry_fixture_m1_nocall.txt`).
- RESULT mutant m2, this reviewer's (accept any review_carry exit: `if (true) return`): the hand and own_commit arms go to contract rc 0 where review_carry gives 1, and the mutant arm passes too. Killed (`ev/recarry_fixture_m2_anystatus.txt`).
- RESULT mutant m3, this reviewer's (drop `--not origin/main` from the candidate range): every arm keeps its wanted rc. names_main is now refused by review_carry instead of by the range filter. This survivor is the one the body discloses under "Unpinned sites": the bound saves cost and changes no verdict. I confirmed that equivalence on these chains (`ev/recarry_fixture_m3_nobound.txt`).
- RESULT null control: base `1059c04a8b`'s `policy_lint.mjs` on the same chains refuses the clean and unpushed recarry (contract rc 1, review_carry rc 0). That is the disagreement the body names (`ev/recarry_fixture_base_null.txt`).
- RESULT remerge_main: `python3 -I tools/audit/seat/remerge_main_selftest.py` printed `10 checks, 0 failed` at the head, which matches the body. `--mutant=remergefresh` gave 3 failed, the three named checks (`ev/remerge_selftest_*.txt`).
- RESULT train.sh: `bash tools/audit/seat/train.sh --self-test` printed `ok (... a checkout behind origin/main under tools/ refuses)`, rc 0. With the `# mut:trainfresh` line deleted it refused with `the checkout's freshness misjudged: ... |add: 0 ran ...`, rc 2. Killed (`ev/train_selftest_*.txt`).
- RESULT finder's harness, both ends: `grep -c pr_tools_fresh` on train.sh and remerge_main.sh prints 0 0 at base `1059c04a8b`, 0 0 at `a59a1b0`, and 2 2 at the head. The body's figure reproduces.
- pr-contract restores the programs `carriedHead` spawns: `tools/audit/seat/review_carry.py` is added to the restore pathspec, and its `tools/pr/app_approve.sh` and `tools/audit/seat/gh_read.py` were already covered by `tools/pr/*.sh` and an explicit entry.
- `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). `tests/closure.py select` at the head reads `MODE: FULL` (closure.py changed), which leaves the suite to CI's run. I did not re-run `tests/entities.py` (2803 checks) and cite CI's `tests / fast` shards, all success at this head.
- Metric moves (step 14): the `INERT_EXCEPT` entry, the `closures.json` entry and the `selftest_closures.json` train-launcher reads (`tests/throwaway_git.sh`, git probes) all follow from what the new fixture and self-test read. Without the fixture and the throwaway-clone self-test, those reads do not exist. CI's `tests / closures` and `governance / instrument-self-tests` are success at the head.
- Merge with main: `git merge-tree --write-tree origin/main 79be125908bce086803f3f151570bc8426419609` exited 0, and the claimnotes ledger driver resolved `tests/closures.json` as a set (`ev/merge_tree.txt`).
- Role contracts: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- carry_audit at the head: 0 finding items. The body's Red checks bullet (`tests / closures` UNDER-SCOPED at `e8ceb243`) is answered by name (`ci-autofix.md`) and carries `Carry: dismissed`.
- CI: `merge_train.py classify 79be125908bce086803f3f151570bc8426419609 --pr 3954` printed WAIT for about 30 minutes, 08:10 to 08:40 UTC, 30 runs; the last line was `WAIT 79be125908bce086803f3f151570bc8426419609 pending: gate red: none`. Every other required context in the packet digest is success (`tests / coverage` was in progress). `tests / nightly-status` is red and is not in the owed-reds set, so it owes no answer. The relay posts this verdict once `gate` is green at this head (`pending-ci:` above).
