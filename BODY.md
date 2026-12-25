R12-TEXT-tools-stable: comments, docstrings and instrument pages of 18 tool files state what their code does at the merge base 3ed506859c.

Findings D5-s5-05, D5-s5-07, D5-s5-08, D5-s6-02, D5-s6-05, D5-s6-06, D5-s10-02, D5-s10-03, D5-s10-04, D5-s10-06, D6-s5-23, D6-s5-26, D6-s5-29, D6-s5-30, D6-s5-31, D6-s5-34, D6-s5-35, D6-s5-36 and D6-s5-38 all reproduce at the base; none was cured by another pull request.
The sentences the verifier rejected (the "fixed point" comment of `tools/audit/classes/p11_write_record.py`) are unchanged.

One string changes at run time, for D5-s6-02: the plan page's phases section pointed at "the group lanes below", which the page draws above it. The `--phases` help of `tools/audit/seat/plan_page.py` is corrected as well: without the option the page takes the file of the plan's own round. Everything else is comment, docstring or instrument page; the AST without docstrings of the other changed `.py` files equals the base's.
Every comment and docstring sentence over 40 words in the nine code files is split.
No policy file changes and no budget moves.
The parts of these issues that lie in this group's files are corrected here: Refs #4386, #4391, #4393, #4396, #4397, #4542. #4390 names no unit in these files.

## Head

ad26e30f7ed0564a622475e4924f473c87b22924, on the base 3ed506859c.

## Mutation proof

The new check in `tools/audit/seat/plan_page.py --self-test` derives "above" or "below" from the order of the two headings in the rendered page. With the word in `tools/audit/seat/plan_phases.py` put back to `below`:

```
plan_page self-test: 170 checks, 1 failed
FAIL groups and phases: the printed direction to the group lanes is the page's order (got: ['group lanes below'])
```

The line was mutated by hand (HAND-OWED): `mutant_run.py --list` draws no `LINE_REVERT` on it, because it sits inside a longer expression. The statement holding it was also deleted by the driver:

```
PROOF tools/audit/seat/plan_phases.py:422 STMT_DEL: killed by tools/audit/seat/plan_page.py, which the diff changed; green on the head and on an inert edit
```

## Null control

At the head the same self-test reads `170 checks, 0 failed`. The finders' harnesses at the base read every count they reported (before column below), except `cloud_relay.sh.md`: 8 against 9, because one row's command prints line numbers that moved. Its sentence was still false and is corrected.
The harness counts that measure a behaviour and not a text stay flat, as they must for a text change: `behaviour.py` reads 3, 1 and 1, and `stages.py` reads 13, at both ends. For those the comment now states the behaviour the harness measures.

## Figures

Harnesses are the finders', at `$EXPORT/dev/audit/rounds/round12/` from the finder refs. Two quote the old wording and stop when it is gone, so a port with that lookup made optional was run at both ends (sha1 of the port given).

- `claims.py` (927b0257, port cc18bfe2): false statements 5 -> 0 in replan.py, 4 -> 0 in ci_predict.py, 1 -> 0 in gate_lock.py; null control guard_pins.py, not in this group, 8 -> 8
- `page_order.py` (62f3ebf6, port 9ff518d4): texts contradicted 6 -> 0, published sentences 1 -> 0
- `run_ledger.py` (4ed80b66): false units 8 -> 0 in plan_page.py, 4 -> 0 in plan_phases.py; units over 40 words 3 -> 0 in each
- `stale_rows.py --file <page>` (73230bb9): cloud_relay.sh 8 -> 0, plan_page.py 2 -> 0, roster_lib.py 2 -> 0, and 1 -> 0 for hooks_setup.py, orchestrator_tick.py, owner_only.py, review_carry.py, review_packet.py and toolchain.py
- `behaviour.py` (b95c065e) and `stages.py` (f0acc826): flat, see the null control
- sentences over 40 words in the nine code files, by the split and count rules of the D5 s10 `battery.py`: 102 -> 0
- `python3 tests/mutation_table.py --scope changed --base origin/main`: unpinned sites 536 before and 536 after; no production line in the diff
- `python3 dev/audit/harnesses/r10_plan_page_mutants.py`: no mutant it ran survived; it stops at each of two stale patterns (see Forward-carry), so those after the first were run by name
- `bash tools/audit/seat/cloud_relay.sh --self-test` with a recording `gh` first in PATH: 591 checks, 0 failed, 38 `gh` calls, so the page no longer calls it offline
- `python3 tests/structure.py`: ratchet passed
- `python3 tests/closure.py select --diff 3ed506859c`: SCOPED, three scripts (class_ratchet.py, doc_claims.py, entities.py), all green

The red history of the commits (`skip red-history ... UNCHECKED`) was not read in this seat; `pr-contract` reads it. The code steps of `prepr.sh` were skipped by the scoped default.

## Red checks

none

## Forward-carry

- `tools/audit/seat/cloud_relay.sh`: three comments state what its page said wrongly: the header ("written only after push-verdict succeeded"), the levels published before the loops, and the confirm arm making no `gh` call. Carry: dismissed: owed to R12-TEXT-comments-tooling, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/n_silent_zero.py`: family C1 anchors `n_` with `$`, so no key that merely starts with it is found (3 of 3 planted keys missed). The text now says so; the pattern is unchanged. Carry: dismissed: owed to R12-GOV-scan-coverage, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/p11_write_record.py`: the rule accepts `number_reading(...)` compared with None as an availability guard, but an unavailable state returns an object. The text now says so; the rule is unchanged. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `dev/audit/harnesses/r10_plan_page_mutants.py`: the mutants `phases-cut-since` and `phases-discovered` match no source line at the base either, and the harness stops at each. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
