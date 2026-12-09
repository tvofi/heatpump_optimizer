CI hotfix, proposal P-R11-MO-CODESCAN-CARRIED (group R11-HOTFIX-CODESCAN-CARRIED). `tools/ci/codescan_wait.py` `carried_over()` read a codeql job as carried over from an earlier attempt only when its `steps` key was absent. Without that, `settled()` stays False on a partial re-run and `pr-contract` fails closed with "this run's codeql jobs were not listed finished after 600 s" (#4154 run 48272629671, job 148249533702; #4120 run 48023103397, job 147957456207).

**Premise, from the real listings** (jobs API, `filter=latest`; verdict/4199 b89e9769 `evidence/`, re-read through `actions/runs/<id>/attempts/<n>/jobs`): a partial re-run lists each carried-over codeql leg under a new job id. The leg carries the run's **current** `run_attempt`, `steps: []`, and the `started_at`/`completed_at` of the attempt it really ran in. The previous head's rule (job `run_attempt` below the run's) therefore never fired on a real listing.

**Signal:** `carried_over(j, run_started)` reads a completed `success` job as carried over when its `started_at` is strictly before `run_started`, the listed run's `run_started_at` (the run object's field; GitHub resets it on a re-run). A leg that runs in the current attempt starts at or after that instant, so with an empty or lagging `steps` list it stays mid-write and unsettled. Both stamps are parsed by `_instant()`, which returns an aware datetime or None. An absent, unreadable or zoneless stamp on either side carries nothing over (fail closed). The rule for an absent `steps` key is unchanged. `source()` passes the own run's `run_started_at`, and `run()` passes the source run's.

Alternatives rejected:
- Accepting `steps: []` as carried over. It reads a current-attempt leg that is mid-write as uploaded; check 23b and check 26 pin that.
- Job `run_attempt` below the run's (the previous head). GitHub produced no such row in the four real listings.
- `completed_at` before `run_started_at`. A leg that started before the attempt is never this attempt's, so `started_at` is the tighter fact and needs no completion stamp.
- An extra `actions/runs/{id}/attempts/{n}` read. The run object already carries the same instant: 11:36:18Z for 48272629671 attempt 4 on both endpoints.

## Head

`50b5bdc2654eab5320d604edd7b69ef1c36fc964`, on PR head 64e893421b5939679c75b4686a79acd83f4587e6, merge base with origin/main d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4 (measured 2026-12-09T13:47:39Z). `git merge-tree --write-tree origin/main HEAD`: clean.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4...HEAD --mutant '<m>' --cmd 'python3 -I tools/ci/codescan_wait.py --self-test'`, one run per mutant. Line numbers are at the head, and the new signal is line 120 (`return began is not None and attempt_began is not None and began < attempt_began`):

- PROOF tools/ci/codescan_wait.py:120 RETURN_DEL: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:120 CMP_BOUND: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit (`<` to `<=`; check 27's equal-start row kills it)
- PROOF tools/ci/codescan_wait.py:118 CONST_SWAP: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:116 CONST_SWAP: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:117 GUARD_OFF: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:115 GUARD_OFF: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:105 RETURN_DEL: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:104 RETURN_DEL: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:77 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:171 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:125 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:141 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:151 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit

Hand mutant, reverting the new signal: line 120 becomes `return False`. The result is `BAD 25 the real re-run listings ...` with all four listings reading `(False, [], "FAIL this run's codeql jobs were not listed finished after 600 s")`, and `28 checks, 1 failed`. The production-shape check turns red.

## Null control

**Fixtures.** Checks 25 to 27 pin the codeql rows of real listings, field for field (job id, name, `run_attempt`, `started_at`, `completed_at`, `steps: []`, status, conclusion), each beside its attempt's real `run_started_at`:

| listing | source | sha1 |
|---|---|---|
| 48272629671/3 | evidence/run48272629671-attempt3-jobs.json | 08c6904bdd033e3d4dd43bac2a5c0d7d5e43475f |
| 48272629671/4 | evidence/run48272629671-attempt4-jobs-latest.json | a0ac9b1e94ffb2649e1abdc2815d6ff3ae360d94 |
| 48023103397/3 | evidence/run48023103397-attempt3-jobs.json | 5a0670e116d7366066b00619ff642ed824617b0e |
| 48023103397/4 | `gh api repos/tvofi/heatpump_optimizer/actions/runs/48023103397/attempts/4/jobs` | read live |

The three `evidence/` files are on verdict/4199 b89e9769. The `run_started_at` values are from `gh api .../actions/runs/<id>/attempts/<n>`: 11:06:14Z, 11:36:18Z, 2026-12-08T23:56:23Z and 2026-12-09T02:37:46Z.

The synthetic `run_attempt` 1-under-2 fixture is deleted.

**What each check asserts:**
- Check 25 (the production shape): each of the four listings is `settled`, has all three legs uploaded, and passes through `run()` to the planted alert.
- Check 26 (a genuine mid-write leg, real stamps): run 48272629671 attempt 2's own codeql rows (jobs 148195888307/378/384) start after that attempt's `run_started_at` of 09:39:25Z. With `steps` emptied they FAIL at the bound. With their real step rows they pass, which shows the FAIL comes from the empty rows.
- Check 27 (fail closed): attempt 4 of 48023103397 FAILs when `run_started_at` is absent (`None`), empty, unreadable (`02:37`), zoneless (`2026-12-09T02:37:46`), or equal to the legs' shared `started_at` (08:50:05Z, which kills `<=`).
- Checks 21 to 24 and 23b are unchanged, and pass.

**Fix reverted (failing test first).** The head's checks were spliced onto 64e89342's production code (the `run_attempt` rule) and run with `--self-test`. Result: `BAD 25 the real re-run listings ...` and `28 checks, 1 failed`. At the head: `28 checks, 0 failed`.

**Harness at both ends.** The full listings (41, 42 and 42 jobs) from the verdict's `evidence/` were replayed through `settled(jobs, x)` and `legs_uploaded(jobs, x)`:
- At 64e89342, with x the run's attempt: `settled False`, `legs []` on all three. This matches the verdict's replay-real-listings-at-head.txt.
- At the head, with x the attempt's `run_started_at`: `settled True`, `legs ['actions', 'javascript-typescript', 'python']` on all three.

## Figures

- `python3 -I tools/ci/codescan_wait.py --self-test`: 28 checks, 0 failed at the head. On the 64e89342 production code with the head's checks, 1 failed (check 25).
- Replay of the 3 verdict `evidence/` listings: 3 of 3 `settled True` at the head; 0 of 3 at 64e89342.
- `_instant` input domain: a corpus of 21 inputs, and every one returned an aware datetime or None, none raised or returned naive. The corpus:
  - `Z`, `+00:00` and `+02:00` offsets, and fractional seconds;
  - a zoneless stamp, a date only, lowercase `t`/`z`, a space separator, and leading or trailing whitespace;
  - `11:36`, the empty string, `garbage`, and an out-of-range date;
  - `None`, `0`, an epoch int, a float, bytes, a list and a dict.
- `mutant_run.py --list --diff d6da72aa...HEAD`, production lines: 13 mutants on lines 77 to 171 probed above, 13 PROOF and 0 SURVIVED after check 27's equal-start row. That row was re-cut after CMP_BOUND on line 120 first survived, because the earlier fixture's legs did not share one `started_at`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL`, reason "tools/ci/codescan_wait.py changes the gate itself". Under fixer step 5 that is left to CI, not reproduced.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the dispatch payload's setup line pins `git config user.name hpo-fixer`, while its standing terms say `user.name tvofi`. The commits use hpo-fixer, which the setup line names as the seat identity. Carry: dismissed: the dispatch payload is out of tree, and the orchestrator renders it

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
