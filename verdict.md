Design review: approve 93919064ff6d8cc8b25039ff5ef4f9e18deac256

Difference review of `fbacc1afa0..93919064ff` against the verdict at `7b4c1b1a1d`. The tree was read at `638ef80fdb`, and the writer and selector scan was also run at the base `3ed506859c`. No finder harness was rerun and no mutant was run. One ruling is still open (below): no fixer is dispatched before it is quoted here.

## The four revise points

1. **Corpus of `guard`: resolved** (`design.md` 2.14, section 5). The rule moves to `mutant_guard.py --check` over `dev/audit/harnesses` and `tools/audit/seat`; the rounds are out, with a reason and a null control. My own scan by the note's definition gives 20, 6 and 40 unguarded writers in the harnesses, the seat tools and the rounds, as stated. The reason for leaving `tests/harness_headers.py` holds: its prefilter skips 5 of the 20, and its recorded closure has no `tools/audit/seat` file.
   Carry: dismissed: resolved in the second note (item D11-k3-24)
2. **Fifth detector: resolved** (2.6, section 4). `path_tokens` on the register at main returns exactly the five programs named. The `N-silent-stop` text already names `tools/audit/seat/pulse.py` as the detector, CI runs that tool's self-test (`governance.yml:1272`), and `non_round_note` exists on that class.
   Carry: dismissed: resolved in the second note (item D11-k3-22)
3. **Six seat drivers: resolved** (2.14, section 4). They are armed in p1 and inside the corpus. By reading, four exit 2 on an unknown name and two end in a `KeyError`, as stated.
   Carry: dismissed: resolved in the second note (item D11-k3-24)
4. **Live scope step: resolved** (2.10). `wave-script` has no job-level `if:`, and no stand-down output reaches it. The live check at main exits 0 in 34 s here; the job took 1 min 39 s to 2 min 15 s in three recent runs, against its limit of 10 min. Nothing found pins the job's steps, and `wiring_gaps` reads `instrument-self-tests` only.
   Carry: dismissed: resolved in the second note (item D11-k3-28)

The other steps of the contract hold: one owner for the guard concern, no grader's new behaviour relied on inside the pull request that adds it, a failing check and a null control per file, no golden or card view touched, and a size that still fits L in two parts.

## Decision open

- **decision: orchestrator.** Which merges first, this group or R12-GOV-selftest-seat. That group's design has since moved to `20f639408a`; it asks the same question, says it works in either order, and proposes itself first because it repairs the stale plants in `r10_roster_sync_mutants.py` and `r10_deeplink_mutants.py` that this group arms. Both notes say that the second to merge drops the `mutant_guard.py --self-test` wiring and rebases. I found no conflict beyond the files both name: its new `UNWIRED` refusal covers `dev/` scripts that code under `tools/` names by path, and no code under `tools/` names the four detectors that get a self-test here.
  Carry: R12-GOV-scan-coverage (item serial-order)

## Notes for the fixer

- 2.10: "in its own run" is not certain for a push. Of the last 12 pushes to main, 8 runs were cancelled. The cap is a state, so the next run that finishes still warns, and the pull request's own run warns before the merge. For the evidence on #4639, choose a push whose run finished, and do not describe the warning as naming the merge that spent the cap.
  Carry: R12-GOV-scan-coverage (item D11-k3-28)
- 2.10: one more refusal can pass on two pull requests and fail after both merge. An exclusion or a `static` entry "matches no tracked path" when each of the two deletes part of what its glob matched. It is rare and repaired by one line, so refusing is right; name it in the body beside the cap.
  Carry: R12-GOV-scan-coverage (item D11-k3-28)
- 2.10: `wave-script` restores `roster_lib.py` and `topic_grammar.py` from the base, while `check_scopes.py` stays the head's and imports `roster_lib` at load. A pull request that adds a name to `roster_lib` and uses it at import or on the live path of `check_scopes.py` would fail there with an import error. Say so in the step's comment, or run the live check before the restore step, with Python set up first.
  Carry: R12-GOV-scan-coverage (item D11-k3-28)
- Section 4 `guard`, "elsewhere 6": if `open` in append mode counts as a write, the scan also returns `tools/ci/prelude.py`, whose `finally` appends to the run's summary file. It writes no tracked file and is outside the corpus. State in `--check` whether append mode counts.
  Carry: R12-GOV-scan-coverage (item D11-k3-24)
- `r10_mandate_guard_mutants.py --null` runs before the clean-tree check and tests the working tree as it is. Arm after that branch, or the null run starts to refuse a modified tree.
  Carry: R12-GOV-scan-coverage (item D11-k3-24)
