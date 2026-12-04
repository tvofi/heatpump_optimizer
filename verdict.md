Fix review: merge 0bc01ce527d0a08f502044b828988e0438cb55a9

bus-nonce: b6d4985ee362baa5ff579dca46e261ce

Round: first (full scope; no prior reviewed head).

Note: figure-stale: the body's `## Mutation proof` and `## Null control` quote `166 checks`; `selftest_scope.py --self-test` prints 178 checks at the head and 177 at the merge base db1bf0b2 (178 with the new case grafted onto base code). The pass/fail outcomes the body states reproduce; only the totals are stale. Carry: dismissed: paperwork on this PR's body, no later stage affected
Note: body-stray: the body's `## Head` section carries a bare `6dbf0a78dae76a62dd7b9ec75d2156206aaa2457` (the code commit, the head's parent) under the head paragraph. The head named and the head measured agree (0bc01ce5). Carry: dismissed: paperwork on this PR's body, no later stage affected

## Findings

- Surviving mutant M2: in `absorb_entries`, normalising only the merged side (`old = table["steps"][sid]` in place of `written_entry(...)`) leaves `--self-test` at 178/0. On a table that `write_table` wrote, `written_entry` returns the same thing (equivalent) unless the tracked set changed since the write so that `collapse` now produces a new `D/**`. In that case the write does change the table, so the count is not a phantom. No defect reaches the PR's failure mode (an empty commit). Carry: dismissed: equivalent on every table write_table produced; the residual case still writes a changed table
- Surviving mutant M6: dropping the dedupe (`touched += [sid]`) leaves `--self-test` at 178/0. No case has two sources touching one step, so a duplicated `added` line, which would inflate the `N read(s) added` count, goes untested. It is cosmetic, because the entries written do not change. Carry: dismissed: count text only, the written table and the commit decision are unaffected

## Evidence

- RESULT: the head under review is 0bc01ce527d0a08f502044b828988e0438cb55a9 = the live PR head (re-read before return); author hpo-author[bot]; diff is `tools/ci/selftest_scope.py` plus `dev/programme/delivery/4088.md`. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT: CI: `merge_train.py classify ... --pr 4088` printed `GREEN 0bc01ce527d0a08f502044b828988e0438cb55a9 pending: none red: none` rc=0, twice (ev/classify1.txt, ev/classify2.txt). The packet's `tests / nightly-status failure` is outside `merge_train.py owed-reds` (ev/owed-reds.txt), so it is neither answered nor a block.
- RESULT: merge: `git merge-tree --write-tree origin/main <head>` rc=0 (ev/merge-tree.txt). The merge base is db1bf0b2, which is current origin/main.
- RESULT: step 1 mutation proof re-run (ev/mutants.txt). M1, the body's own mutant (`wrote[k]` to `entries[sid][k]`): 2 failed, the same two checks the body names. M4 (no `collapse` in `written_entry`): 1 failed, the phantom case. M5 (no `compact_probes`): 2 failed. M7 (no `touched` append): 10 failed. M3 (flags diffed on the raw union) survives as an equivalent mutant, because `written_entry` keeps flags via `**v`. M2 and M6 survive, see Findings. Not vacuous.
- RESULT: step 3 null control: the head's new self-test block grafted onto the base code gives `178 checks, 1 failed` with the FAIL on the 47301135812 phantom case; the head gives 178/0 (ev/null-control.txt, ev/selftest-head.txt). The base without the graft gives 177/0.
- RESULT: the base-side real failure is confirmed from main's own log, selftest-absorb run 47301135812 at db1bf0b2: `SELFTEST-ABSORB OWED 1 read(s), 1 step(s)` followed by `SELFTEST-ABSORB PUSH-REFUSED git commit rc=1` and `LAND push-refused` (ev/run47301135812.log), which matches the body.
- Not verified: the body's real-artifact figures (base `1 read(s) added`, head `0 read(s) added`, and `cmp` identical). `selftest_absorb.py beat --at <base|head> --run <the eleven>` returned `SELFTEST-ABSORB UNREADABLE`, because the artifact zip redirect host is refused by this seat's network policy (`Forbidden (agent proxy: no rule or network setting allows this host)`, ev/beat-*.txt). The 12.7 s and 23.2 s wall figures were not re-taken either. The mechanism is pinned by the committed self-test case and its null control above.
- RESULT: step 6 class: `absorb_entries` is the only site that set-diffs a measured entry against a committed one by membership. `drift`, `drops` and `precheck` compare through `covers()`, which answers for `D/**` and ancestor directories, so a compacted read is not reported there. The class is one seam, and the diff covers it. The body names no enumeration rule; this is a one-seam class, and the absence of a rule is not read as compliance.
- RESULT: step 9: the finder is main's selftest-absorb red. The committed harness is the new `--self-test` case, built by the fixer and reproducing that red's mechanism, a probe under a listed `dirs` entry.
- RESULT: steps 4 and 5: no claim file, golden, `VERSION`, manifest or `RELEASE_NOTES.md` is touched in the three-dot diff. Step 14: no budget, closure or ledger figure moves. Step 16: no actuator path.
- RESULT: red checks: the body's `## Red checks` answers the main selftest-absorb red. The cheaper detector named is the added self-test case in `instrument-self-tests`.
