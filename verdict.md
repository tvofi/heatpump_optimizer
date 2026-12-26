Fix review: blocked 0445b7ff4aa7c3fc9e1357309b0dcae9b82a3e78 harness: 41 of the 42 proposed causes rest on one unrelated line each of two merges, and a shallow clone proposes wrong causes silently
pending-ci: gate

Round 1. Merge base 959b258ff49d51b2a8e3d45f9c74910b8077b85f. Every instrument beyond the tool itself was built by this reviewer and is described below, not committed.

## Blocking

1. **The backfilled causes are not read from the fixes.** `propose_cause` blames product lines only when the merge touches any (`spans = product or [...]`), and `--unanimous` is met by a single line.
   - #4924 changes 245 files. Its only removed line under `custom_components/` is a comment in `thermal_model.py` line 762 that renames a test file. That comment line gives all 32 rows with cause #1808, across 7 groups, 6 of which are process or test-suite groups.
   - The same tool with the product-first choice removed reads 1602 lines and 207 candidates for #4924, and proposes nothing, by majority or unanimously.
   - #4817 gives all 9 rows with cause #3837 from one sentence in `.cursor/rules/claim-files.mdc`, the generated copy of a rule. Its `.md` source is excluded as documentation; the copy is not.
   - So 41 of 42 proposals say nothing about their bugs. The figure "injected 42 of 371" and the lines for D0, D3, D5, D9, D13 and D14 are not earned. Only #4867's row (298 lines) has a basis. Each wrong proposal also lets a reviewer confirm it without a note.
   - Asked: read a bug's cause from the changed lines that belong to its own group (the roster holds the group's files), with no product-first choice, and leave out generated copies. Where one merge fixed several groups and the lines cannot be told apart, propose nothing. Then rebuild the backfill and the figures.
   Carry: R12-OWNER-BUG-CAUSE
2. **A shallow clone proposes a wrong cause with no warning.** Blame stops at the clone's edge and the edge's pull request takes the older lines. Measured in a depth-60 clone against full history: #4924 reads #4919 (full: #1808), and #4922 reads #4918 (full: none, no majority). Cloud seats start from a shallow clone. Asked: refuse, or read unread, when the repository is shallow, with a test.
   Carry: R12-OWNER-BUG-CAUSE
3. **The rules that decide a proposal are not tested.** Six of my eight added mutants survive the three self-tests: `--unanimous` ignored; the product-first choice dropped; test, dev and doc files counted; an unnamed later commit read as `original`; escape issues owing nothing; a proposed cause outside its own candidates accepted. Finding 1 sits on two of these. Asked: a check that kills each one that stays.
   Carry: R12-OWNER-BUG-CAUSE
4. **Round 12's close also owes causes for older rounds' escapes.** Read from the refs (`--roster-ref`, `--register-ref`, `--round 12`) the tool counts 394 bugs, not 371, and refuses on 24 issues that come only from round 10 and 11 groups (#3117 to #3885). `close_refusal` hands `bug_refusal` the groups of every loaded round. The code says the duty starts at round 12, and the body gives only the one-roster figure. Asked: take escapes from the target round's roster, or state the 24 and why they are owed.
   Carry: R12-OWNER-BUG-CAUSE
5. **A planted wrong cause can still pass.** The order's null is "a planted wrong cause is refused". `bug_why` accepts, without a note, a row whose `proposed` was written by hand to match (`#99999` in both), and a confirmed cause that is only a minority candidate. It also accepts `reviewer:handoff/<topic>@<sha>`, a fixer's own ref, as the confirmer. Asked: at least require a note whenever the confirmed cause differs from `proposed.cause`, and refuse a `handoff/` ref; say in the guide that `proposed` itself is not re-derived.
   Carry: R12-OWNER-BUG-CAUSE

## Verified

- Body mutants: both killed, by the checks the body names. My other two killed: the rca file not required; a weakened bug owing nothing.
- Self-tests at the head: loop_ledger 0 failed, roster_edit 335 checks 0 failed, roster_lib 135 checks 0 failed.
- Both ends, same roster: the base prints no line about any bug; the head refuses 370 bugs. Both exit 2, the base for one unrelated unrecorded group.
- Figures: 320 rows; 42 of 371 with every per-dimension number reproduced from the published roster and register, as arithmetic. Finding 1 is about what they mean.
- Sources: 319 row keys are verified or weakened bugs of the published register on plan/r12, with the same dimension; the last, #4867, is a merged pull request. Every group exists on the published roster. The 51 register ids the body counts without a row are all in that register and in no group. No row, note or message in the diff or the body refers to anything outside those sources.
- `VERSION`, the manifest version, the notes heading and the claim files are untouched. The structure ratchet passes. The new data file is inert by the `dev/audit/` prefix. The head merges cleanly with main.
- Combination matrix: no file under `custom_components/` changes, so no install setup is reached and no plant run was made.

## Not checked

- `tests/entities.py` did not finish within 100 s here at either end; the gate answers it.
- The red history was not read here.

RESULT proposals-resting-on-one-line=41/42
RESULT shallow-wrong=2 of 3 merges compared
RESULT reviewer-mutants survived=6/8 body-mutants killed=2/2
