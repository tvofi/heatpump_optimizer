COMPLETE
# build-r13-gate-1a

Two branches, each one commit on main dfbf802919299ce411797f86236c64797bddbb83 and independent of the other. No pull request was opened and nothing merges before v12.0.0. The decision this serves: whether round 13 can start with one way to merge.

| ref | head | what |
|---|---|---|
| `handoff-wip/r13-gate-1a` | ea4b22cacc8d0753eacb332784c039e527048500 | step 1a: the old way to merge is gone, and each merge call left reads a green `gate` (28 files, +282 / -2111) |
| `handoff-wip/r13-gate-trial` | 53a9d71a08f429a1fd3c71df8b45d633f2a17052 | step 2: the kind `record` and two SHADOW lines; nothing decides (6 files, +430 / -24) |

`git merge-tree --write-tree` of the two gives no conflict at these heads. The combined tree was not tested.

## Step 1a

**Gone:** everything in Appendix C's first list. That is the program, its page, its index line, its two lines in `governance.yml`, its 2 + 13 table entries, the sentence in `standing-merge.md`, the receipt parser and its facts, the train's waivers, the carry modes, the `ci-runner` role, and their tests. Outside `dev/audit/`, `dev/programme/` and `RELEASE_NOTES.md`, a search for `ciproxy|ci-receipt|ci_receipt|agy_cloud_admin_merge|ReceiptResult|probe/ci-` finds nothing.

**Nothing else changed its answer:** `head_ready.decide`, old against new, over 3,773,952 generated decisions without a receipt: 0 differences, 34 distinct answers.

**The gap that was there.** With `gate` in the ruleset, the old `classify --stage merge` refused an absent, red or pending `gate`. With `gate` not in the ruleset it answered GREEN to all of them. The calls now ask for `gate` by name, through one reader in `merge_train.py`.

| merge call | `gate` read before it |
|---|---|
| `merge_train.py` `Train.land` | new, directly before the call |
| `merge_train.py` `sweep_bots` | `record_row.py --require-green`, which now asks by name and no longer takes `skipped` |
| `merge_pr.sh` (the review's 654) | new, `merge_train.py gate-at <sha>`, the last read before the call; else `GATE REFUSE` |
| `selftest_absorb.py` `merge_open` | new, directly before the call. **The review's list did not have this one** |
| `nightly.yml`, record pull request | `record_row.py --require-green`, as above |
| `dependabot-automerge.yml` | none: `--auto` lets GitHub wait, so it protects only while the ruleset requires `gate` |
| web seats (`web-fragments.md`, three `web-*.js`) | text only: `gate` with conclusion success, read last |
| the owner's button | GitHub's ruleset alone |

Direct pushes to main (`stamp.py`, hpo-ledger) are no merges and stay as decision 0011 has them.

**Tests that fail before and pass after,** every other fact green: `land` 7 cases, `merge_pr.sh` 6, `record_row.py` 6, `selftest_absorb.py` 7 (absent, red, cancelled, skipped, pending, unreadable, mixed suites). A green `gate` merges as before. 10 of 10 mutants turn a self-test red.

**For the reviewer:**
- `selftest-absorb.yml` gets `checks: read` for the new read. That the token can read with it shows only on the first live pass; a failure there refuses the merge. Of the 12 newest merged pull requests of this job, the 6 the bot merged itself all had a green `gate`.
- `classify --json` loses `ci_source`, `receipt_ref`, `receipt_head`, `carried_from`, `notes` and the `source` of a red. No reader is left in the tree. **A program outside the tree that reads them was not looked for.**
- `land` now needs a green `gate` in a rehearsal on a `batch/` base too, and `--ignore-red gate` does not lift it.
- `owner_only.py` no longer names the old signing key's file, as Appendix C says. If that file still lies on a machine, delete it there.
- Policy text changed: `standing-merge.md` and the web seats' merge text. The owner approves these before a merge.
- Known limit, for step 1b: before an approval `gate` is green with "not reviewed yet", and these reads accept that.

## Step 2

The design's `rule.patch` applied unchanged. On top of it:
- `ci.yml` has the input `record`. A dispatch without it keeps its title and its kind.
- A pull request's gate prints `SHADOW with a full record: ...` and `SHADOW with no record: ...`, each with kind, pull request, base and attempt from the event. Other runs print one `SHADOW none` line.
- The outcome and the exit code come from `judge()`, which does not know a record. An exception, a failed read or 45 seconds without an answer gives `SHADOW unread: ...` and leaves the exit code alone.
- "With none" is a record that holds no name; no earlier note defined it.
- Added reads: one per earlier attempt of a code run at the head. None when all are at attempt 1, one in the trial.

**A re-run gate whose prelude was cancelled,** in the self-test: it still decides `FAIL prelude: cancelled` with exit 1, and SHADOW reads PASS with the record and REFUSE without. Whether GitHub gives a runner to `gate` alone on attempt 2 is what the trial itself has to show.

**Tests:** `gate.py` 180 checks before, 293 after; `prelude.py` 181 before, 187 after. The design's own programs against this tree: `attack2.py` `DIFF 0` with 76 real runs answered as today, `mutants.py` `survivors 0`. The same 12 parts removed in turn: the self-test in the tree catches all 12.

**Two files beyond the design's list for step 2:**
- `merge_train.py` `gate_outcome` read every line after `FAIL` as a reason, so it now leaves SHADOW lines out. A checkout with the older copy would read them as reasons until it is updated.
- `tests/entities.py` pins the inputs of `ci.yml` and gets the new one.

**For the seat that runs the trial:**
- Close the draft pull request afterwards, and say so in its body.
- If a file in `tools/ci/` changes on main after the draft's base, the sweep may start a fresh code run instead of re-running the cancelled gate.
- A record run does not yet leave out units already green at the head.

## Checks

Full lists with return code and last line: `logs/1a-checks.txt`, `logs/trial-checks.txt`.

| check | step 1a, ea4b22cacc | step 2, 53a9d71a08 |
|---|---|---|
| `tests/entities.py`, whole | rc 0, `ALL 3498 ENTITY CHECKS PASSED` | rc 0, `ALL 3498 ENTITY CHECKS PASSED` |
| `policy_lint.mjs` | rc 0, `FIXTURE ok: 98 error(s) hold 329 pins ...` | the same |
| `brief_lint.mjs` | rc 0, `REPIN ok: ...` | the same |
| `tests/structure.py` | rc 0, `STRUCTURE RATCHET PASSED` | the same |
| `prepr.sh`, scoped, no body | rc 1, one refusal | rc 1, one refusal |
| `prepr.sh --self-test` | rc 0, `637 passed, 0 failed`, on the tree before the last one-line test edit | not run |

- Untouched main: `tests/entities.py` rc 0, `ALL 3498 ENTITY CHECKS PASSED`.
- **The one refusal of `prepr.sh` on each branch is "check scopes":** D5 s10 with 4847 units on 1a and D5 s9 with 4688 on the trial, where at most 4500 are allowed. Main has the same two numbers, so neither branch caused it. The scopes need a new cut before any pull request that touches them passes.
- The gate's scope is `MODE: FULL` for both, because each touches a gate file. The full suite was left to CI, as `fixer.md` step 5 says.
- Red history was not read here (`boxlint`). `actionlint` is not installed here.
- The archscore was not run: nothing under `custom_components/` changes.

## Questions for the owner

1. **What may a lead do by hand when GitHub's checks are down, or GitHub itself?** With the old program gone, this is what is left:
   - *GitHub down:* nothing can merge. Work, commits and local checks go on. No written procedure was found.
   - *Checks down, GitHub up:* a repository admin can edit the ruleset by hand. `merge_pr.sh` and `land` still refuse without a green `gate`; the owner's button and dependabot do not.
   - `tools/ci/ruleset_cutover.py --disable` does not work as it stands: it demands the earlier list of 17 required checks, and main requires one (as the design review read it live).
   - The deploy key can push to main past all checks. Decision 0011 allows it for stamp commits only, and that is a rule on paper.
   - Recommended: wait for GitHub, and allow one exception, the owner's own edit of the ruleset, written down with its reason. It costs waiting time during an outage.
2. **May 1a go first, before the rest of step 1?** Recommended: yes, as the design review says.

Token count: about 0.53 million (step 1a) and 0.32 million (step 2) for the two builder seats, the lead seat's not reported.
