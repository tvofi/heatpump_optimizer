Fix review: merge 326e712f4ce452a5308a99227724ec0fd764050e
pending-ci: gate

Group R12-GOV-ledger-tools, first review round, a handoff review (no pull request yet). Merge base 3ed506859c7eb4922c8154e888eacd2f318eee49. The role contracts are unchanged between that base and main 0e6d4a5b3d, and the handoff ref still held this head when the verdict was written. The body read is the one on the handoff's body ref, and it names this head.

## What was run

RESULT mutation proof: the three named reverts (text_ledger.py:218, ledger_merge.py:1098, fold_ledger.py:271) are each killed by the tool's own self-test, and each is green on the head and on an inert edit.
RESULT mutants of the diff, tool list, run once per tool: in changed non-test code 7 survive, all in text_ledger.py (lines 200, 232, 262 twice, 303, 304 twice). Read from the code, the first four cannot change a comment, a string or its line, and the last three concern only an unfinished template. Every other survivor in a tool's own file is an edit to its self-test code.
RESULT finder harness skipped_comments.py (sha1 9b2741b71eb8): card.mjs skipped 336 at the base, 0 at the head; perturbed 0 at both; card_browser.mjs 0 at both.
RESULT verifier harness skipped_by_position.py (sha1 476c79d71443): total 439 at the base (352 card.mjs, 87 the shipped card), 0 at the head.
RESULT finder harness register_merge.py (sha1 147b4fe52447), register without its final newline: refused 1 at the base, 0 at the head; null control 0 at both.
RESULT verifier harness register_real_merge.sh (sha1 2ded22739bc7), same input: with the driver exit 1 at the base and exit 0 with both entries at the head; with a final newline exit 0 at both; without the driver exit 1 at both.
RESULT D5-s6-09: 6 of the 6 named unit ids listed at the base, 0 at the head.
RESULT --replay 2026-12-22 in a clone of main 0e6d4a5b3d, 421 merges: without the driver the base prints 0 everywhere, the head 105 for structure_budgets.json and 23 for closures.json; with the driver 0 at both. The body's 25 and 9 were taken over 220 merges and were not re-derived; the direction agrees.
RESULT reviewer's own oracle (acorn from Node, comments and their lines plus every quoted string): the 148 tracked JavaScript files agree, 0 disagree, 17294 comments; about 6500 JavaScript files from outside the repository agree, 0 disagree, 30 left out because acorn does not parse them or they hold a carriage return or HTML-comment mark.
RESULT shell: scan_c_like returns the same value at base and head for all 275 shell, YAML and TOML files read.
RESULT self-tests of the four changed files pass at the head and on the head merged with main 0e6d4a5b3d. comment_ratchet: 2264 long units at both ends, OK. check_scopes passes at both ends.
RESULT tests/structure.py passes at the head, on main and on the merge of the two. The structure refusal recorded beside the body did not reproduce against this main.
RESULT merge-tree with main 0e6d4a5b3d: clean, no conflict.
RESULT untouched by the diff: VERSION, manifest, release notes, custom_components, golden and claim files, every budget file, closures.json. No fixture can move, so env_drift was not run.

Not run here: the gate and the mutation table (CI's), and the red history of the range. Whether a required check goes red on the pull request is therefore unread.

Class: the finder's rules were run again. For D5-s8-10 the readers of units_of and scan_c_like all take the repaired function. For D5-s6-01 every ledger routed by name is in a format the driver accepts, now checked by the self-test, and fold_ledger.py is the only tool found that writes the register.

## Non-blocking notes

- Note: scanner-residue: scan_js still misreads some valid JavaScript, and the text after it is lost without a word, as in D5-s8-10. Found by hand, confirmed against acorn: a regex holding a quote after `export default`, after the empty block of a `case x:` or a label, after a `return` and a block on the next line, or after a `++` that opens a new line; and a division after a function or class expression, or after a variable named `of`. The base loses the regex spellings too, but it read the three division spellings, so those are new. No file among the 148 tracked or the 6500 outside has one, which is why this does not block. The docstring now names no such limit. `default` in OPERAND_WORDS should cover the first, not tried here; the others deserve a sentence or a refusal. Control: the same comment after the same line without the regex or division is listed.
  Carry: R12-GOV-selftest-seat

- Note: carry-missing: the body lists 11 long comments of the shipped card for R12-TEXT-card, but that group's roster row at 9bd179c0b9 does not mention this group or the finding, and has no after-edge on it. Its fixer would not see the list. The list belongs in its brief by the merge.
  Carry: R12-TEXT-card

- Note: carry-missing: the 18 long comments of tests/card.mjs are listed in the body for R12-TEXT-comments-tests, which runs after this group; the body marks the carry dismissed. The list belongs in that group's brief by the merge.
  Carry: R12-TEXT-comments-tests

- Note: class-rule-missing: the body names no enumeration rule. Each finding is one seam and no issue is attached, so it does not block; the finder's rules were used instead.
  Carry: dismissed: the rules were run here and returned no open seam
