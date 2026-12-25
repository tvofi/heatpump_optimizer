Fix review: blocked ad26e30f7ed0564a622475e4924f473c87b22924 text-false: four sentences this diff writes or rewrites state what the code does not do (n_silent_zero.py D2, review_packet.py.md introduced-red, ci_predict.py SELFTEST SCOPE, plan_page.py.md phase axis)
pending-ci: gate

Round 1 of R12-TEXT-tools-stable, base 3ed50685. All 19 findings are corrected and the diff changes no behaviour but one printed word and one help text. What blocks is small: four sentences to put right. It blocks because true text is this group's whole product, and a harness that looks for the old wording cannot see a new false sentence.

## What blocks

**1. `tools/audit/classes/n_silent_zero.py`, D2.** New text: "Every such expression in tools/ is flagged". The sweep reads the integration and `tools/replay` only (`SCOPES`). Proof: the same expression planted in `tools/plan/` or `tools/audit/seat/` is not flagged (25 before, 25 after); in `tools/replay/` it is (26). See `ev/d2_probe.txt`.
Asked: name `tools/replay`.
Carry: R12-TEXT-tools-stable

**2. `instruments/review_packet.py.md`, introduced-red.** Rewritten text: "an unreadable head job or one still running refuses". In `review_packet.py` a running job is an advisory (`intro_adv`), and an unreadable one refuses only at the third unread in a row (`unread.escalated`, `ESCALATE_AFTER = 3`). The old sentence was false in the same way; the diff rewrites it and keeps the error.
Asked: say advisory for a running job, and refusal at the third unread.
Carry: R12-TEXT-tools-stable

**3. `tools/pr/ci_predict.py`, module docstring.** New text puts SELFTEST SCOPE among the arms that "run CI's own command". CI runs `selftest_scope.py check --traces`; the arm runs `selftest_scope.py precheck`, which no workflow runs. This is the same list D5-s10-03 found wrong.
Asked: take it out of that list, or say it runs the tool's seat-side `precheck`, graded as CI's step does.
Carry: R12-TEXT-tools-stable

**4. `instruments/plan_page.py.md`, round phases.** The paragraph is rewritten and still says the page draws the phases "on the file's own time axis". `render` passes the plan's axis (`time_axis(plan)`), and the page's self-test checks exactly that. Only `plan_phases.py --html` uses the file's own.
Asked: say the plan's axis.
Carry: R12-TEXT-tools-stable

The next round is the delta: these sentences, and any of the notes below the fixer takes along.

## The diff changes no code

- The seven Python files other than `plan_page.py` and `plan_phases.py` have the same syntax tree as the base once docstrings are set aside. `web-fix-wave.js` has the same 3648 tokens.
- `plan_page.py` changes its `--phases` help and gains one check; `plan_phases.py` changes one printed word, "below" to "above".

## Mutation proof

With the printed word put back to "below", `plan_page.py --self-test` reads 170 checks, 1 failed, and the failed one is the new check. At the head it reads 170 and 0.

## The finders' harnesses, base to head

Every text count falls to 0 and the null controls stay flat: `ev/results.txt`. The fixer's figures are confirmed, 102 sentences over 40 words to 0 among them. The harness for `cloud_relay.sh.md` reads 8 at the base where the finder reported 9, as the body says.
The ledger harness leaves 18 reworded units of the two plan files unchecked at the head, so its 0 does not cover them. They were read against the code instead.

## Every changed statement read against the code

Four read-only checkers of this review went through all 18 files; the code that decides the four items above was run or read a second time. Apart from the four above, no changed statement was found false, and no split sentence lost or turned a condition.

## Also checked

- Green at this head: the self-tests of `replan.py`, `ci_predict.py` and `plan_page.py`, `check-wave-script.mjs` (310), `doc_claims.py` (485), `class_ratchet.py` (27 classes, 0 failed).
- Main has not touched these 18 files since the base. `git merge-tree` against main at 638ef80f leaves no conflict.
- No budget, claim file, golden file, `VERSION` or notes in the diff, and no added local path. No policy file.
- The packet's structure refusal is main's own: `structure.py` on an export of 638ef80f prints the same unrecorded gain, `inherited_excess_loc` 810 against 811. The coordinator has answered it: this head records nothing.

Not run: `entities.py`, which holds `gate_lock.py`'s self-test, and the mutation table; both are CI's. No check runs or red history were read: there is no pull request.

## Notes

- Note: imprecise, `ci_predict.py`: "Every arm but REF PRIVACY ... is scoped to what the three-dot diff adds or changes, so a red main already carries is not charged". AGREEMENT, GRADER and the mutant drivers are only started by the diff, and then grade the whole tree. REF PRIVACY's content check does read only added lines. Better than the old sentence, not yet right.
Carry: R12-TEXT-tools-stable
- Note: imprecise, `replan.py`: "already working (`LIVE_STAGES`, or `--live-refs`/`--in-flight` evidence)". Given evidence, it overrides the stage: a group in a live stage with no ref and no pull request is not working. The plan.json shape also omits keys the plan holds, as before.
Carry: R12-TEXT-tools-stable
- Note: imprecise, `cloud_relay.sh.md`: the ledger line has a third way in, a refused push whose new tip already carries the tree. The `handoff-no-pr` exemptions omit a tip that a live `fix/*` head carries.
Carry: R12-TEXT-tools-stable
- Note: imprecise, `n_silent_zero.py` C1: the key list leaves out names ending in `_n`, which the pattern matches.
Carry: R12-TEXT-tools-stable
- Note: imprecise, `hooks_setup.py.md`: with an empty `orch-checkout`, `git_identity.py` prints nothing; the `UNREADABLE` line needs a path in it.
Carry: R12-TEXT-tools-stable
- Note: slip, `roster_lib.py.md`: "Import it; It has two CLI forms".
Carry: R12-TEXT-tools-stable
- Note: body-unpublished: the body is on `handoff-wip/text-tools-stable-body` only, held by the packet. Its four forward-carries wait for the orchestrator to land them on the roster.
Carry: R12-TEXT-tools-stable
