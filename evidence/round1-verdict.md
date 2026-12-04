Fix review: blocked 0ce2c62c51d00b90f2c92f57404caab646924a3f class-open: prepr 7d rule A matches f only as a file path; a deleted-sentence naming the function holding the drawn site (the RCA 6.1 shape, in _boost_ceiling_c) passes rc 0

bus-nonce: a9fffe221e5136ca86b6077a5a53cab6

## Block

Round 1 (first review, full scope).

`unpinned_line()` rule A (tools/pr/prepr.sh, the awk after `# Rule A`) compares the backticked name only with the path part of each site key (`p == t` or `p` ends in `/t`, after stripping `:line`). R11-RCA-MUTATION-VACUOUS.md section 5 rung 3 states rule A as "a site in/from/inside `f` was deleted or 'no longer exists' when the head still draws a changed-line mutant in `f`", and its worked cases name functions, not files: section 6.1's probe A lines name `pump_arbiter.py:936 GUARD_OFF` "in `_boost_ceiling_c`", and section 6.2's #3731 case is "`zone_trajectories` returns early". Rule B in the same diff already resolves a site's enclosing `def` (`encl()`), so the function-name domain is reachable with the code this PR adds.

Probe (ev/t3.sh, the head's `unpinned_line` extracted verbatim to ev/fn.sh): a body saying "The cap guard in `_boost_ceiling_c` was deleted; the mutant site no longer exists." over the one drawn site `m.py:2 GUARD_OFF`, which sits inside `def _boost_ceiling_c`, returns rc 0 (`disposes of all 1 site(s)`). The same sentence naming `m.py` returns rc 1 (ev/t.sh case a1 and the PR's own self-test). The body does not disposition the function-name domain, and the self-test has no case for it.

Repair: let rule A also match `t` against the enclosing function of each drawn site (rule B's `encl()`), with a refusal case naming a function and a null control naming a function that holds no drawn site.

## Findings

- `ci_rerun.inherited_read`'s exception branch (`return 2, f"UNREAD {e}"`) is unpinned: the hand mutant `return 0, ...` leaves `ci_rerun.py --self-test` at 19 checks, 0 failed (ev/mutants-py.txt), so a timeout or OSError reading as CLEAR, which the body says never happens ("an unread head is never CLEAR"), is not detected by any check. Owed with the rule A repair: a case where the injected `run` raises and the result is rc 2. Carry: R11-CLOSEOUT-POLICY-FRICTION

## Evidence

- Head reviewed: `0ce2c62c51d00b90f2c92f57404caab646924a3f` (ev/HEAD.txt); `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- `git merge-tree --write-tree origin/main 0ce2c62c51d00b90f2c92f57404caab646924a3f` exits 0: no conflict.
- Diff (ev/diffstat.txt): 11 files, no `custom_components/`, no `VERSION`, manifest or notes heading, no claim file, no `*_budgets.json`.
- Self-tests at the head: `ci_rerun self-test: 19 checks, 0 failed`; `ci_pause self-test: 29 checks, 0 failed`; `inherited_red self-test: OK`; `bash -n bus.sh` 0 (ev/selftests-py.txt); `bus self-test: 260 checks, 0 failed` (ev/bus-selftest.txt); `bash tools/pr/prepr.sh --self-test` exit 0 (ev/prepr-selftest.txt).
- Mutants killed (ev/mutants-py.txt, ev/mutants-bus.txt): ci_rerun `and hold` -> `and False` (3 failed); `hold_line` always None (3 failed); ci_pause tip=green guard off (1 failed); `irc != 0` guard off (2 failed); `keep.append(r)` deleted (2 failed); default read off `train.run` (1 failed); bus.sh pending `tip=green` -> `tip=NOPE` (`260 checks, 1 failed`, matching the body's figure); bus.sh not-ready read forced CLEAR (`260 checks, 2 failed`).
- Mutant surviving: ci_rerun `return 2, f"UNREAD {e}"` -> `return 0` (19 checks, 0 failed); carried under Findings.
- Rule A/B probes (ev/prepr-7d-probe.txt): A refuses `inside`/`removed` and a `path:line` form; ignores fenced text; B refuses a relative key, a backticked `mutation-autofix` and the `name(` form, and passes another function named (null control). A misses the function-name form (the block).
- ci_pause count: the body's Null control section says 29 at `357d44970b`, its Figures say 28 at `050dd5b31e`; 29 at this head.
- No finder's harness is named (the packet: "Finder's harness: none named"); the measurements above are this reviewer's own probes.
- CI: `merge_train.py classify 0ce2c62c51d00b90f2c92f57404caab646924a3f --pr 4081` read WAIT throughout (ev/classify.log, last `WAIT ... pending: gate red: none`); the block does not rest on CI.
- Friction counts under the body's `## Figures` were not re-derived by this reviewer (the packet's figure_lint resolves all 18 commands; the counts themselves are as the body states).
