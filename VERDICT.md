Fix review: merge 235d667b493eca8fe57fe2e7d82a5ee7abebc540

bus-nonce: 72cc8ac6738382fe1cb4def34b4a5b1c

Round: 3

## Evidence

- RESULT round: 3, the delta over 6235dda2dd503f704aa93c279f4c763ba97bd4d4 (verdict/4127 12e580d1, blocked mutation-vacuous). git diff --stat between those commits names tools/audit/seat/churn_guard.py, tools/audit/seat/churn_guard_selftest.py and tools/audit/seat/instruments/churn_guard.py.md. The three-dot diff and that delta name no custom_components/ path, so the review does not widen. Head re-read before publish: pulls/4127 head.sha is this line (ev/HEAD.txt).

- RESULT block: the round-2 vacuous pins fail. Each edit was applied to a copy of churn_guard.py and judged by churn_guard_selftest.self_test_reads, the cases run() counts: a false case is the FAIL line, and run() raises SystemExit(1) before its MUTANTS loop. The clean `python3 -I tools/audit/seat/churn_guard.py --self-test` at this head is 132 checks, 0 failed (ev/selftest.txt).
  - nodriver_text, nodriver_binary, nodriver_unset, nodriver_unspecified, nodriver_empty and nodriver_set: KILLED by `hot files: 9 merge values plus a failed read, held unless a named driver resolves`. The case lists the six NO_DRIVER members plus ledgermerge, union and claimnotes as literals. It does not read cg.NO_DRIVER.
  - attr_strip_revert (rstrip of CR/LF reverted to strip) and attr_rstrip_all (rstrip with no argument): KILLED by that case.
  - attr_rc (the `rc == 0 and` guard dropped) and the CONST_SWAP the diff draws on line 384 (`rc == 0` to `rc == 1`): KILLED by that case.
  - pages_per_page (the requested page size 100 changed to 50, and to 101): KILLED by `pages: 203 rows read as pages 1, 2, 3 of 100 and stop at the short one` and by `pages null: a short first page is the last`.
  - pages_le (`<` changed to `<=`), a stop of `< 101` and a stop of `< 99`: KILLED. The 99-row null is what kills `< 99`, so the stop is pinned at 100 together with the requested size.
  ev/hand_r3.txt, ev/swap_rc.txt.

- RESULT check-attr: in a scratch repository, git check-attr merge prints `a: merge: ` with a trailing space for `merge=`, and set, unset, text, binary, unspecified and union for the other lines. strip() parses the empty value as `merge:`, which is not in NO_DRIVER, so the sharer would be dropped. rstrip of CR/LF parses it as the empty string, which is in NO_DRIVER, so it is held. union is dropped. ev/attr_parse.txt, ev/attr_raw.txt.

- RESULT __main__: `python3 tools/audit/seat/mutant_run.py --probe --diff 3f27f27d60...HEAD` with `--cmd 'python3 -I tools/audit/seat/churn_guard_selftest.py'` exits 0. PROOF tools/audit/seat/churn_guard.py:456 GUARD_OFF and PROOF tools/audit/seat/churn_guard.py:457 CALL_DEL, each killed by churn_guard_selftest.py, which the diff changed, and green on the head and on an inert edit. ev/probes_main_dunder.txt.

- RESULT list: `mutant_run.py --list --diff 3f27f27d60...HEAD --path tools/audit/seat/churn_guard.py` prints 298 MUTANT lines, the count the body states. The full arm was not re-run. At 6235dda2 it left five survivors; lines 75, 171 and 221 are unchanged in this delta and remain the body's Unpinned sites, and 456 and 457 are the PROOF lines above. The changed assignment's drawn CONST_SWAP was executed and killed. ev/mutant_list.txt.

- RESULT replay: `churn_guard.py replay --fixture tools/audit/seat/fixtures/churn_3907 --now 2026-12-04T21:00:00Z` exits 0 and prints `LEVEL CHURN-CP #3907 9a1622a9 ep=1 score=45 MAIN-ABSORB RR,LV B72=1 B24=0 H72=13 RR=3 LV=909299b6`. ev/replay_3907.txt.

- RESULT CI: check-runs on this head are 105 success, 73 skipped, 10 cancelled and 1 failure. The failure is tests / nightly-status. merge_train.NOT_GATING names nightly-status, so it is not an owed red, and the body answers it. A cancelled conclusion is not a failure. ev/check_runs.tsv.

- RESULT merge: `git merge-tree --write-tree origin/main HEAD` exits 0 and its stderr is `LEDGER-MERGE: resolved tests/closures.json`. ev/merge_tree_stderr.txt. The three-dot diff does not touch VERSION, the integration manifest version, the RELEASE_NOTES heading, or either claim file.

- RESULT D12: the three-dot diff names no custom_components/ or www/ path, so no axis is reached.

- RESULT prior residuals: ownreds_tail, checkruns_name and failed_created stay the body's Unpinned sites. Those lines are not in this delta. The packet's carry_audit line at this head is `CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)`.
