Design review: revise fbacc1afa0e7fd391e28f0079ba0edfaaf9adeca class-open: the new refusals miss sibling sites, and as written p2 turns its own checks red on files the note does not name

Read at the design SHA, whose base is `3ed506859c`. Roster row read at `e60cc4b45a`. No finder harness was rerun and nothing was executed against the findings; the counts below come from read-only AST scans and from `fold_ledger.path_tokens` on the committed register.

The split, the seams, the evidence table and the size fit the group. The scan of `dev/audit/harnesses` reproduces exactly (20 unguarded writers, 15 selecting drivers), and so do the marker claim (6 marked files, one prose mention) and the three classes that are open with a detector. Four points need a change.

## Revise points

1. **class-open: `guard` is specified over one directory and would run over two.** `design.md` 2.4, section 4 `guard`, section 5 last paragraph. The contract scan reads `_contract_paths` (`tests/harness_headers.py:852`), which is `dev/audit/harnesses` and every `dev/audit/rounds/round*`: 1784 files, 399 of them harnesses. The same `finally` scan, counting only `write_text`, `write_bytes` and a git checkout or restore, finds 23 more modules under `dev/audit/rounds`, for example `dev/audit/rounds/round11/D3/s1/prescreen.py:380` and `dev/audit/rounds/round4/D3/prescreen_r4.py:216`. So p2 would be red at p1's head, where section 5 expects nothing, and section 4 allows no exemption for them. Fix wanted: say which corpus `guard` and `selection` grade. Either restrict both to `dev/audit/harnesses` and give the reason the frozen rounds are out, or list the round modules and allow their exemptions. Add a null control for the choice.
   Carry: R12-GOV-scan-coverage (item D11-k3-24)

2. **class-open: a fifth detector program qualifies and is not named.** `design.md` 2.6 and section 4 `Detectors` say four. `path_tokens` on the committed register also returns `dev/audit/harnesses/pulse_replay.py`, cited by the `detector` field of `N-silent-stop` (status `detector`). It has no self-test; its argument parser exits 2 on `--self-test`. The new check would therefore report `UNCONTROLLED` on the committed register, against section 5's null control of 0 violations. Fix wanted: add it to p1 with an offline self-test, or cite it outside the `detector` field, since that text names `tools/audit/seat/pulse.py` as the detector and the replay as its evidence. State which.
   Carry: R12-GOV-scan-coverage (item D11-k3-22)

3. **class-open: six in-place mutant drivers outside the scanned directory.** `design.md` section 4 `guard` scans `dev/audit/harnesses` only. These also rewrite tracked files in place, restore them only in `finally`, and do not use `mutant_guard`: `r10_deeplink_mutants.py:653`, `r10_ledger_mutants.py:198`, `r10_mandate_guard_mutants.py:90`, `r10_roster_ops_mutants.py:454`, `r10_roster_sync_mutants.py:192` and `r10_stamp_round_mutants.py:145`, all under `tools/audit/seat/`. Only `r10_mandate_guard_mutants.py` handles SIGTERM (line 129). Fix wanted: arm them in p1, or say why they are out of scope, and say whether the p2 rule reaches them. Their selectors already exit non-zero on an unknown name, by reading.
   Carry: R12-GOV-scan-coverage (item D11-k3-24)

4. **architecture-unsound: the live scope step is placed where the merges that spend the cap do not run it.** `design.md` 2.10. `instrument-self-tests` does not run on a light push whose files are only under `docs/` or `dev/`: `light` is true and `selftests` is `none` (`tools/ci/prelude.py:534` and 710-713; the job's `if:` in `.github/workflows/governance.yml:283-289`). #4639 is about the text units of D5 and D6, which such a merge can spend, and it asks that the drift surface at the merge that spends it. Fix wanted: put the step in a job that runs on every push that calls the workflow, or state that the warning waits for the next push that runs the job and why that is enough. `wave-script` has no job-level `if:`; a push-only condition on the step would keep it off pull requests.
   Carry: R12-GOV-scan-coverage (item D11-k3-28)

## Decision needed

- **decision: orchestrator.** Two designs state opposite orders for `tools/audit/fold_ledger.py`. This note's section 6 puts the group before R12-GOV-selftest-seat; that group's design at `2ebfb4aea1`, section 6, puts itself before this one. It was handed off after this note. The same ruling settles a double claim: both designs wire `mutant_guard.py --self-test` into CI (section 4 here, section B there). Whichever goes second drops that wiring.
  Carry: R12-GOV-scan-coverage (item serial-order)

## Notes for the fixer

- Run `guard` and `selection` before `_CONTRACT_PREFILTER` returns (`tests/harness_headers.py:931`). It skips any file with no numeric or timing word, and 5 of the 20 unguarded writers are such files. Plant one of that kind in the self-check.
  Carry: R12-GOV-scan-coverage (item D11-k3-24)
- Count the guard as used only when the module imports it and calls `arm` or `guarded`, so that a comment naming it does not pass.
  Carry: R12-GOV-scan-coverage (item D11-k3-24)
- 2.11: say which reading is recorded. With a limit of 1.5 times the record, readings that spread by just under 1.5 can let a real doubling pass on the cheapest machine if the record is the highest reading (2 / 1.49 = 1.34). Require both that the highest reading passes and that twice the lowest is refused.
  Carry: R12-GOV-scan-coverage (item sysid-frontier-grade)
- 2.12(c): a prototype of the wider pin check newly reddens one file, `dev/audit/rounds/round10/catchup/arch-s2/probe_scrub_mixin.py`. It is frozen round evidence, so the exemption the note allows covers it.
  Carry: R12-GOV-scan-coverage (item 4888-notes)
- `tools/audit/check_scopes.py:1043` turns an undecodable file into an empty text without a message, and p2 edits that file. Fix it for a text suffix, or name it in the body as out of scope.
  Carry: R12-GOV-scan-coverage (item parse-skip)
- R12-GOV-metrics also adds steps to `.github/workflows/governance.yml` and entries to `tools/ci/selftest_closures.json`, which section 6 does not list. The second to merge re-records on Linux.
  Carry: R12-GOV-scan-coverage (item serial-order)
