Fix review: request-changes 763eb053d8c36964e2c377d16926ebb12a515f37

R12-TEXT-dev-docs, base 33fe6194ce, 10 commits, 117 files, +250/-233. The whole diff was read against the code and tools at main. Most corrections hold. Nine lines do not, listed below; four of them also change what a seat must do.

## Blocking: a policy page demands something else than before

1. `dev/governance/roles/standing-merge.md:11`. Track S was "budget-file, code-owned policy, or claim-file"; it is now "a workflow, claim, grader or budget file, or a bot head". A code-owned policy head no longer waits for the serial route on this page. `orchestrator.md:214` still names it under Track S ("never auto-batched"), and `tools/audit/seat/batch_build.py` `serial_reason` still returns "touches code-owned path". The new words match `merge_fastpath.py` `file_class` only. Two tools disagree at main, so this needs a decision, not a text correction. Restore the line. If it is to move, move `orchestrator.md` with it in a policy change.
2. `dev/governance/rules/writing-for-agents.md`, "One living handover". The duty to update the handover with the merge it records is gone and nothing says when it is updated. The old "in the same pull request as the merge it records" was false (a pull request cannot name its own merge). True form: updated in the record pull request that follows the merges, and `updated-for:` names the newest merge the text reflects. `tests/entities.py` says so itself: "Name the merge, not the commit that carries the edit". The new "a commit already on `origin/main`" permits any old commit.
3. `dev/governance/dimensions/D6.md:14`. "run before D5's comment pass" is deleted. The finder is right that no tool orders it (D5 and D6 seats are dispatched together), but the owner's words quoted on the same page put 1-2 before 3. Dropping the order demands less of the seat and hides that the tool and the ruling disagree. Keep the words, and carry the tool gap.
4. `dev/governance/dimensions/D0.md:49-52`. The page no longer tells the seat to read the model gap of `regret_oracle.py grid`. The tool prints `C_model` and `model_gap` per grid cell and judges each against `thresholds.band_model_gap`, so "`grid` prints `C_real` and `C_same`" is also incomplete. True form: `grid` prints `C_real`, `C_model`, their gap and, at plant level `plain` only, `C_same`.

## Blocking: false, or vaguer in order to be true

5. `dev/programme/HANDOVER.md:533` still says "`tests.yml` matrixes both declared interpreters"; the matrix holds 3.14 alone. The builder's result calls D6-k2-4 "rewritten before this pass". That finding's own harness (`h_handover.py`) reads MISMATCH=1 at this head, on this line. Correct the sentence.
6. `dev/governance/dimensions/D12.md:72`. "(U+L), not effective UA" replaces "below effective UA". `sysid.py:539-541` gives the direction: above effective UA where the ratio is under 1, below it where over 1. Say that. `D5.md` step 3 ("above the effective UA ... once the ratio leaves 1") has the same one-sided error and is untouched.
7. `dev/governance/rules/finding-propagation.md`, last paragraph. "`brief_lint.mjs` lints only the files present" drops the warning that a role contract gets no read-back at all. True form: it lints the roster and carry files that are present, a scripted edit that matched nothing passes it, and no tool reads a role contract back.
8. `dev/governance/roles/verifier.md:3`. "You are a verifier of your dimension" is vaguer, and `CLAUDE.md` still says "the one verifier per dimension". `audit-verify.js` gives each finding one verifier and splits a large dimension into shards. True form: "You are the one verifier of the findings you are given."
9. `dev/audit/harnesses/r10_dhw_start_hysteresis.py:20-21` contradicts itself: "judges the written target (the stepped gap: 58 on a 5 degC step, written 55, judged against 58)". `WRITTEN_C` is the floored set-point whether or not the tree has the field, so runs are judged against 55. Drop "judged against 58".

## The builder's "true by now", ten taken

True: D6-k2 on D7 (the name stands only inside the owner's quoted brief), D8, D10-criteria, D13 (`fetchWindow` reads comments and reviews), D14 (`prototype-only` is in the list), D17 (comfort step), k2-24, k2-21 (the refresh job), D11-k2-29 (`trap_liveness`: stale_traps=0).
False: D6-k2-4, item 5.

## Merge order

| branch | trial merge with this head | lines that meet |
|---|---|---|
| r13-policy-standin e6bae18a88 | clean | same files, other lines: `CLAUDE.md`, `fix-review.md`, `HANDOVER.md` |
| pull request 5798 e8222f7e22 | CONFLICT | `fix-review.md` about line 59: here the prepr sentence is shortened, there it is deleted |
| r13-loops-end-p2 471138d129 | clean | none |
| r13-checks-say-red 387f073caf | clean | same files, other lines: `h8_single_scenario.py`, `fix-review.md` |

Each branch merges cleanly with main alone. Land 5798 and r13-policy-standin first, then this branch, which then drops its `fix-review.md` hunk. The other two go in any order. With r13-policy-standin merged in, `rules_sync --check` passes and the budgets hold.

## Checks at the head

| check | reading |
|---|---|
| `policy_lint` | 0 errors |
| `policy_lint --budgets` | every row within its cap or band: always-loaded 3611 of 3849, corpus 70422 of 71988, fixer 6263 of 6352 |
| `rules_sync --check` | ok |
| `policy_lint --pr-body` | 0 errors; red history not read (no token) |
| `brief_lint` | exit 0 |
| `tests/doc_claims.py` | not finished: stopped by hand after 25 minutes on a loaded machine, no failure printed; the pull request's checks decide it |
| `boost_freeze_fold_walk.py` | every arm printed to its last control line; no exit code was kept |

No changed line names a machine path, a person other than tvofi, or an opinion of a person. Version, manifest and release headings are untouched. The harness notes "Frozen evidence" were run or checked by their anchor for eleven files; each fails as its note says.

## Notes

- Note: body: it says the units left by `D6/s5/run_checks.py` are named under Forward-carry. At this head the script still contradicts 23 units of `HANDOVER.md` (25 at main), 14 of `ABOUT.md`, one each of `CLAUDE.md`, `ratchet-budgets.md` and `RULINGS.md`, and most are not named. Name them or state the count. Carry: R12-TEXT-dev-docs
- Note: `HANDOVER.md`: a trap the script still contradicts names `--approval-carry` as the verdict carry. Carry: R12-TEXT-dev-docs
- Note: `dev/README.md:544` has trailing spaces on an otherwise blank diagram line (`git diff --check`). Carry: R12-TEXT-dev-docs
- Note: `D0.md` Traps: the deleted bullet leaves a blank line inside the list. Carry: R12-TEXT-dev-docs
- Note: `D8.md` step 4: "the sensors README and the card name to a new user" is hard to parse. Carry: R12-TEXT-dev-docs
- Note: `r11_dhw_unflagged_charge_heat.py:83`: the rows lost `true_offset_k`, but the next sentence still explains it. Carry: R12-TEXT-dev-docs
- Note: `r10_seat_selftests_mutants.py`: one comment line lost its indent. Carry: R12-TEXT-dev-docs
- Note: `standing-dispatch.md` Routing drops the check by `queue_pre_flight.py`. Correct, since that tool validates a merge queue and not the model queues. dismissed: the tool never did what the page said
- Note: `SECURITY.md` names the tab "Security and quality"; that is the hosting site's label and was not checked here. dismissed: not decidable from the tree
