R12-TEXT-tools-stable, round 2: comments, docstrings and instrument pages of 18 tool files state what their code does. This round repairs the four sentences the review of ad26e30f found false, and the others a sweep of the diff found false in the same way.

Findings D5-s5-05, D5-s5-07, D5-s5-08, D5-s6-02, D5-s6-05, D5-s6-06, D5-s10-02, D5-s10-03, D5-s10-04, D5-s10-06, D6-s5-23, D6-s5-26, D6-s5-29, D6-s5-30, D6-s5-31, D6-s5-34, D6-s5-35, D6-s5-36 and D6-s5-38 are corrected.

One string changes at run time, for D5-s6-02: the plan page's phases section pointed at "the group lanes below", which the page draws above it. The `--phases` help of `tools/audit/seat/plan_page.py` is corrected as well. Everything else is comment, docstring or instrument page.

No policy file changes and no budget moves. `inherited_excess_loc` is recorded by batch D1 and is left alone here.

The parts of these issues that lie in this group's files are corrected here: Refs #4386, #4391, #4393, #4396, #4397, #4542. #4390 names no unit in these files.

## Head

c49d43d02195ae016f9a3d0675a4a64aa84bce57, on the base 3ed506859c.

## The four blocked sentences

1. `tools/audit/classes/n_silent_zero.py`, D2: the family is flagged in `tools/replay`, not in all of `tools/`, and only as the two-operand `<x>.get(...) or {}|[]`.
2. `tools/audit/seat/instruments/review_packet.py.md`, `introduced-red`: a running head job is an advisory; an unreadable one is an advisory until the third unread render in a row for that pull request, which refuses. The page says that the head-ready line refuses separately.
3. `tools/pr/ci_predict.py`: SELFTEST SCOPE is out of the list of arms that run what CI runs. The text says it runs `selftest_scope.py precheck`, which no workflow runs, where CI runs `check --traces`.
4. `tools/audit/seat/instruments/plan_page.py.md`, round phases: drawn on the plan's time axis; the file's own is used only by `plan_phases.py --html`.

## The sweep

Checked: every sentence `git diff 3ed506859c ad26e30f7e` adds or rewords in the 18 files, against the code it describes, by four read-only passes split by file. Then every sentence `git diff ad26e30f7e` of this round's first draft adds, by a fifth pass that had not written them. That fifth pass found 13 more to correct, most of them in sentences this round had just written; they were corrected and were not swept a third time. The passes read the code; they ran it for the four predicates named below.

Corrected besides the four:

- `tools/plan/replan.py`: which groups count as already working with and without `--live-refs`/`--in-flight`; when a post-closure or deferred group starts; the tiers' source and the production tier's savings rule; the coordinator exemption; what `--check` compares in the summary; when a plan is stale; the two `--measure-*` options; `segments`; the plan.json shape, now said to be the main keys only; the lane rule's order; legacy carries of a discharged group; how `production_groups_since` names a group.
- `tools/pr/ci_predict.py`: which arms can charge a red main already carries; REF PRIVACY's identity and what its registry check reads; GRADER's exemptions; the SELFTEST SCOPE, STEP REPLAY, CLASS RATCHET and SELF-TEST READS scopes; the rc rule; the carry arm's part of `pr-contract`; the clone's `origin/main`; the plant self-test's nulls and arms.
- `tools/audit/classes/`: C1's key rule names `_n`; p11 accepts a `number_reading(...)` tested for truth too.
- `tools/audit/seat/plan_page.py`, `plan_phases.py`: the done label's last fallback; the axis ticks as dates the file does not carry.
- `tools/audit/seat/instruments/`: `cloud_relay.sh.md` (the ledger line's third way in, the `handoff-no-pr` exemptions, what follows an update, the pending-ci rules, the BODY-ONLY causes), `review_packet.py.md` (the signal list, the roster snapshot advisory, the job-step read), `hooks_setup.py.md` (an empty `orch-checkout`), `review_carry.py.md` (`bus.sh dispatch` without the flag), `roster_lib.py.md` (the "Import it; It has" slip).

Run, not only read: the C1 pattern, the D2 scan, the p11 truth test, and `ref_privacy.Identity.made` for the runner's identity.

`web-fix-wave.js`, `gate_lock.py`, `n_swallowed_failure.py`, `orchestrator_tick.py.md`, `owner_only.py.md` and `toolchain.py.md`: no changed sentence was found false; they are byte-identical to ad26e30f.

## Mutation proof

The check in `tools/audit/seat/plan_page.py --self-test` derives "above" or "below" from the order of the two headings in the rendered page. With the word in `tools/audit/seat/plan_phases.py` put back to `below` at this head:

```
plan_page self-test: 170 checks, 1 failed
FAIL groups and phases: the printed direction to the group lanes is the page's order (got: ['group lanes below'])
```

The line was mutated by hand (HAND-OWED): `mutant_run.py --list` draws no `LINE_REVERT` on it, because it sits inside a longer expression.

## Null control

Unmutated at this head the same self-test reads `170 checks, 0 failed`. The syntax trees of the six `.py` files this round changes, docstrings set aside, equal those of ad26e30f.

The harness counts that measure a behaviour and not a text stay flat, as they must for a text change: `stages.py` reads `wave_passes=13` at both ends, and `behaviour.py` reads 3 and 1 at both ends for `silent_zero_n_keys_missed` and `solve_recompute_not_planner`. Its next arm stops in this box on a missing stub attribute (`run_tail`) at both ends, so it was not re-read here.

## Figures

Harnesses are the finders', exported from the finder refs (`handoff/audit-r12-find-*`), sha1 beside each, run at 3ed506859c and at this head.

- `$EXPORT/dev/audit/rounds/round12/D6/s5/stale_rows.py --file <page>` (73230bb9): cloud_relay.sh 8 -> 0, plan_page.py 2 -> 0, roster_lib.py 2 -> 0, and 1 -> 0 for hooks_setup.py, orchestrator_tick.py, owner_only.py, review_carry.py, review_packet.py and toolchain.py
- `$EXPORT/dev/audit/rounds/round12/D5/s6/run_ledger.py --file <file>` (4ed80b66): false units 8 -> 0 in plan_page.py and 4 -> 0 in plan_phases.py; units over 40 words 3 -> 0 in each. It leaves 11 and 7 reworded units unchecked at the head (0 at the base), so its 0 does not cover them; the sweep read them
- `$EXPORT/dev/audit/rounds/round12/D5/s10/claims.py` (927b0257): 4 false statements in ci_predict.py and 1 in gate_lock.py at the base; guard_pins.py, not in this group, 8. At the head it stops on a quoted wording that is gone, so it gives no count there
- `$EXPORT/dev/audit/rounds/round12/D5/s6/page_order.py` (62f3ebf6): 6 texts and 1 published sentence contradicted at the base. At the head it stops on a quoted wording that is gone, so it gives no count there
- These harnesses look for the old wording and cannot see a new false sentence; the sweep above is the check for that, and it is a reading, not a count
- `python3 tools/pr/ci_predict.py --base origin/main`: no closures, fast, governance or instrument red predicted
- `python3 tests/closure.py select --diff 3ed506859c`: SCOPED, three scripts: `doc_claims.py` 485 checks passed, `class_ratchet.py` and `entities.py` exit 0
- `node tools/policy/check-wave-script.mjs`: 310 passed, 0 failed; `python3 tools/plan/replan.py --self-test`: 0 failed; the self-tests of `ci_predict.py` and `cloud_relay.sh`: exit 0
- `python3 tests/structure.py`: ratchet passed at this head, and on this head merged with main at 638ef80f in a clone. The review packet runs it on an export, which holds no history, and refuses there: `inherited_excess_loc` reads 810 against a recorded 811. An export of main at 638ef80f without this diff refuses on the same row, so the gain is main's own and this head records nothing (batch D1 does)

The red history of the commits (`skip red-history ... UNCHECKED`) was not read in this seat; `pr-contract` reads it. The code steps of `prepr.sh` were skipped by the scoped default.

## Red checks

none

## Forward-carry

- `tools/audit/seat/cloud_relay.sh`: three comments state what its page said wrongly: the header ("written only after push-verdict succeeded"), the levels published before the loops, and the confirm arm making no `gh` call. Carry: dismissed: owed to R12-TEXT-comments-tooling, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/n_silent_zero.py`: family C1 anchors `n_` with `$`, so no key that merely starts with it is found (3 of 3 planted keys missed). The text now says so; the pattern is unchanged. Carry: dismissed: owed to R12-GOV-scan-coverage, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/p11_write_record.py`: the rule accepts `number_reading(...)` compared with None as an availability guard, but an unavailable state returns an object. The text now says so; the rule is unchanged. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `dev/audit/harnesses/r10_plan_page_mutants.py`: the mutants `phases-cut-since` and `phases-discovered` match no source line at the base either, and the harness stops at each. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/pr/ci_predict.py`: `repairs()` prints the REF PRIVACY repair line for every `instrument` red that is no STEP REPLAY, so a SELFTEST SCOPE red is told to run `ref_privacy.py --check` too. Read in the code, not changed, since this group changes no behaviour. Carry: dismissed: no behaviour change in this group, for the orchestrator to route to a tooling group's roster row

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
