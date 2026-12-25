Two ledger tools answered wrongly and said nothing: the comment enumerator skipped comments after a regular expression literal holding a quote, and the register's merge driver refused the file its own writer leaves.

Group `R12-GOV-ledger-tools`, findings D5-s8-10, D5-s6-01 and D5-s6-09. No issue is attached to the group.

- **D5-s8-10** (`tools/audit/text_ledger.py`). `scan_c_like` had no regular expression state, so a quote inside one opened a string that hid the comments up to the next quote. JavaScript now has its own scanner, `scan_js`. It knows where an operand is expected, so a slash there opens a regular expression and a slash elsewhere divides. It also follows a template literal through the code inside `${...}`. Shell keeps the old rules, moved unchanged into `scan_sh`.
- **D5-s6-01** (`tools/merge/ledger_merge.py`, `tools/audit/fold_ledger.py`). The driver accepted a file only with a final newline, and `fold_ledger.py`, the register's writer, wrote none. The register committed at the base happens to end in a newline, so the finding does not reproduce on those bytes; it returns at the next `fold` or `refresh`, and does reproduce on the bytes those write. The driver now reads either ending and writes the newline, and `fold_ledger.py` writes it too.
- **D5-s6-09** (`tools/merge/ledger_merge.py`). The six comments are corrected. For one of them the code was wrong and the text right: `--replay` promises a column without the driver, but took its attributes from the merge's first parent, which routes the ledgers since the routing landed. The column now reads git's empty tree.

Alternatives and why each lost. Taking comments from a JavaScript parser: Python has none here, and every gate that reads a comment would need Node. Reusing `tokenize` of `tools/audit/archscore/metrics/card.py`: it returns tokens without positions and drops comments. Only restoring the newline in `fold_ledger.py`: a branch cut earlier would still be refused.

The docstring of `tests/comment_ratchet.py` called the JavaScript line numbers unreliable. They now agree with a real parser on every comment, so that sentence is corrected here (text rule, ADR-R12-049).

## Head

`326e712f4ce452a5308a99227724ec0fd764050e`, measured against `origin/main` at the merge base `3ed506859c7eb4922c8154e888eacd2f318eee49`.

## Mutation proof

Each is the fix's own revert, `python3 tools/audit/seat/mutant_run.py --probe --diff 3ed506859c...HEAD --cmd 'python3 <file> --self-test' --mutant '<site>'`, run at `93ab24ef30`; the one commit after it adds one spelling to the self-test of `tools/audit/text_ledger.py`.

- `PROOF tools/audit/text_ledger.py:218 LINE_REVERT: killed by tools/audit/text_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/merge/ledger_merge.py:1098 LINE_REVERT: killed by tools/merge/ledger_merge.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/fold_ledger.py:271 LINE_REVERT: killed by tools/audit/fold_ledger.py, which the diff changed; green on the head and on an inert edit`

By hand, at the head: the line of `scan_js` that ends a regular expression literal, left expecting an operand, fails `a comment after a regex literal, a division or a template is listed on its line (297 spellings)`.

The new checks at the base code: with the base scanner, `tests/comment_ratchet.py --self-test` fails on `a 41-word sentence planted at each line-comment run of tests/card.mjs is read: 855 of 962` and on the same row of the shipped card, `669 of 684`. With the base `_format`, `ledger_merge.py --self-test` fails on the three rows of a real `git merge` with a final newline missing, and with the base `--replay` on the row `the column without the driver reads a tree that routes no ledger`. With the base writer, `fold_ledger.py --self-test` fails on `refresh ends the register with one newline`.

Every mutant of the changed code in the three tools, the tool's list and by hand, at `93ab24ef30`: 267 run, 239 killed (6 by a 20 s limit), 28 survived, all in `tools/audit/text_ledger.py`. Two shared one missing spelling, added in the commit after; one of the two is the hand mutant above. Of the other 26, 16 read as equivalent and 10 differ only on input no parser accepts, such as an unclosed bracket or an unfinished template. The equivalence is judged from the code, not proved.

`python3 tests/mutation_table.py --scope changed --base 3ed506859c`: 536 unpinned sites at the base and 536 at the head. The diff has no production line, so its scope is empty.

## Null control

- A 40-word sentence planted at the same 962 and 684 places adds no long unit: 18 to 18 and 152 to 152. With the base scanner: 0 to 0 and 141 to 141.
- The register merge with a final newline exits 0 and keeps both entries, at the base and at the head. Without the driver it exits 1 at both.
- `tests/card_browser.mjs` has no such literal: 0 skipped comments at both ends.
- Two final newlines are still refused as no writer's format.

## Figures

The finder's and the verifier's harnesses, run from the round's refs (`handoff/audit-r12-find-d5-s6`, `-s8`, `handoff/audit-r12-verify-d5-late`), are named by sha1.

- `skipped_comments.py` (sha1 9b2741b71eb8): skipped comments of `tests/card.mjs` 336 of 3162 at the base, 0 at the head. Under its perturbation, 0 at both.
- `skipped_by_position.py` (sha1 476c79d71443), by position over the nine files it reads: 439 at the base (352 in `tests/card.mjs`, 87 in the shipped card), 0 at the head.
- `register_real_merge.sh` (sha1 2ded22739bc7), on the register without its final newline: with the driver, exit 1 and two markers at the base, exit 0 with both entries at the head. On the bytes committed at the base it exits 0 at both ends.
- `register_merge.py` (sha1 147b4fe52447), same input: refused 1 at the base, 0 at the head.
- D5-s6-09: of the six unit ids the finding names, `python3 tools/audit/text_ledger.py units --dim D5 tools/merge/ledger_merge.py` lists 6 at the base and 0 at the head.
- `python3 tools/merge/ledger_merge.py --replay 2026-12-22` in a clone of main, 220 merges: without the driver the base prints 0 conflicts for every ledger; the head prints 25 for `tests/structure_budgets.json` and 9 for `tests/closures.json`. With the driver both print 0.
- Every comment and its line, `scan_js` against the acorn parser: of the 148 tracked JavaScript files 143 agree and none disagree, over 13446 comments; 5 are left out for holding an HTML-comment mark or not parsing. The self-test's own JavaScript spellings were checked against the same parser.
- `python3 tests/comment_ratchet.py --show`: 29 long comments become visible, 2235 to 2264 in scope. The ratchet measures both ends with the head's scanner, so it holds and no budget or record moves.
- User-visible strings (D6) of the shipped card: 3908 units at the base, 3825 at the head. The units that go are pieces of code read as text between two strings.

The comments that become visible, for `R12-TEXT-comments-tests` (`tests/card.mjs`, 18), by first words:

- "Outside air is drawn open, tanks are drawn closed" went with them
- An override now lasts a fixed window from the moment it is
- Every path whose class STARTS with `series`, not only the ones whose
- Nothing painted over the lanes may eat pointer events
- One applied 15 hours ago has 5 left, but the user editing
- Patching the wrong class left `menu.offsetWidth`/`offsetHeight` `undefined` the whole time
- R10-SAV-WOOD-HEAT: the reference has no wood
- R10-UX-SETUP: a label that does not fit its line WRAPS
- R11-D12-apply-schedule-dhw: an install whose published topology says it has no hot water
- R4-D4-01: the lane strip's own labels
- R6-D4-01: the headline score pill is a control
- Re-dating the plan against the real clock made these checks depend on
- The ceiling has to come from the integration, not from a literal
- The floor (min-width/min-height 24 px on the zoom pair, the chips
- The model computes one t_mix and feeds both circuits from it in
- The stub hands every element the same constant rect, so the narrow
- The stub's chartwrap rect is 900x400
- This fixture's own editable-range geometry never taps past x=651

For `R12-TEXT-card` (the shipped card, 11):

- The "Why now" block (R10-WHY-NOW-WIDGET): the current step's drivers
- What moves a sub-score off its reference
- A null value is "no evidence yet", never zero
- How far apart the two are is not checked: the thermostat's cost
- It reads only the advisor sensors that are on by default
- Precedence is the order an owner asks in: a plan they pinned
- The entry id is not in `hass`
- The hover says what the score is; the sub-scores ride the same
- The narrative arrives already rendered in Home Assistant's language
- The options-flow step each opt-in needs
- The published `lines` remain the source for any row the card cannot

## Red checks

none seen. The scoped gate (`GATE_SCOPE=auto`, five scripts) and the unconditional scripts pass locally: `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/closure.py selftest`, `tests/layout.py`, `tests/structure.py`, `tests/harness_headers.py`, and the claims check of `tests/env_drift.py`. The first two ran again at the head; the others ran at its first commit, `e759073b47`, after which only self-test cases and one bracket rule of `scan_js` changed. `python3 tools/pr/ci_predict.py --base origin/main` predicts no closure or instrument red. The red history of the commits between main and this head was not read here.

## Forward-carry

- The 18 long comments of `tests/card.mjs` listed above, for `R12-TEXT-comments-tests`, which holds #4395. Carry: dismissed: the owner is a round 12 group, and the carry audit reads the round 11 roster until main holds round 12
- The 11 long comments of the shipped card listed above, for `R12-TEXT-card`. Carry: dismissed: the owner is a round 12 group, and the carry audit reads the round 11 roster until main holds round 12

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
