Group R13-DOCS-CHANGE-FIRST, for tvofi's order of 2027-01-01: "Yes, build the simpler form".

**What changes for a reviewer.** When a pull request alters what product or tool code does, the reviewer first writes down, from the diff alone, what a reader could notice: screens, menus, order, lists, counts, defaults, names, what is written when. Then they search the README, `docs/`, the strings and translations, `services.yaml`, `blueprints/` and the tool's own page for those facts, and name every sentence the change makes false.

- In text a user reads, such a sentence blocks the pull request until it is corrected there.
- In developer text it is a note with its `Carry:`.
- The verdict carries one line: `Docs: <facts> | <words searched> | <sentences, or none>`. If nothing is noticeable: `Docs: none: <why> | none | none`.
- A review of a later round answers for that round's delta.

**What the tools do.** `bus.sh push-verdict` refuses a `merge` or `blocked` verdict without a well-formed line where one is owed, and prints the shape. The review packet says beforehand whether the line is owed and for which files, and lists the changed constants and labels as a start. The fixer does the same reading before the handoff.

**What owes no line.** A change of comments, docstrings or layout; a change outside `custom_components/` and `tools/`, so tests only; a Markdown page; a pure move. Comments and layout are decided by `code_of` in `tests/comment_ratchet.py`, which the tree already had. The tree had no test for a pure move, so `pure_move` is new: the changed files hold the same top-level statements before and after, and an import changed only to follow one. Anything it cannot read, such as JSON, YAML or Python that does not parse, owes the line.

**Verdicts in flight.** Each dispatch now also notes its nonce in `$HPO_BUS_STATE/docs-nonces`. A nonce that is not there was minted before this merged, and its verdict posts without the line. The dispatch record itself keeps its six fields, because `cloud_dispatch.py` and three bus checks read its exact shape.

**Two things to know before approving.**

- A cloud reviewer's verdict is refused too when the line is missing, after that reviewer has ended, and then shows as an owed `probe-refused` row. An exemption would have left the cloud reviews without the rule. `cloud_dispatch.py`'s prompt therefore names the step.
- An outside contributor's verdict gets its nonce when it is adopted, so one written before this merges is refused if its change owes the line.

**What the contract gave up** to stay inside its caps, nothing raised: the advice against classifying a claim conflict by line shape (the driver's marker, kept, decides it); "say which round this is" (`bus.sh dispatch` counts the rounds); where scoped pre-check lines are answered and where a rebuilt instrument lands (both are in `fixer.md`); the restated verdict grammar at its end; two dates.

**Not decided by any tool.** Whether the listed facts are complete, and whether a named sentence sits in user or developer text. `pure_move` does not notice a moved function that reads a different global of the same name in its new file.

## Head

24e4a25e47d20451584926388d61cd1aa600a82b

## Mutation proof

Before the production change, the new bus checks gave 21 failures, all of them docs-line refusals. With it, each line below was removed or bent alone; every one turned checks red:

- the gate call in `push_verdict`; the note at mint in `dispatch`: every refusal check
- the exemption for an unnoted nonce: "minted before the rule still posts"
- the delta scope; the files of the reviewed head: the delta checks
- `pure_move`; its import origins; its statement order: the move checks
- the comment and layout comparison: "changed in its comments alone is not named"
- the empty-field, words-searched, placeholder and one-line tests: the malformed-line checks

## Null control

No mutant: the same checks are green. These post without a line: a change of comments and docstrings, of layout, of tests only, a pure move, a whole file renamed, a tool's page, a delta that is a comment. A well-formed line posts, and so does a `none: <why>` line.

One existing bus check changed its plant: the unrelated fetch in the FETCH_HEAD case is now planted after the first fetch that writes FETCH_HEAD, because the gate's own earlier fetch writes none. The adoption fixture's verdict gained a line, and a check that it is refused without one.

## Figures

- 21 failures before the change: `bash tools/audit/seat/bus.sh --self-test`, with this branch's checks over main's `push_verdict`

## Red checks

none

## Forward-carry

The blind replay once a round, over the study's 21 merges: keep the step while readers find at least 7 of the 25 sentences, withdraw it below that. It is in the closure step of `dev/audit/README.md`. Carry: dismissed: landed in that file by this pull request

## Friction

none

## Approval

Owed: tvofi's approving review, since this changes what a fix reviewer and a fixer must do.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
