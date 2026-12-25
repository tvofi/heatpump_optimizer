Design review: revise 662e1e7c8f2b36ddf560e02b2373e4389bedf1bd: class-open -- p1.5 refuses a cloud reviewer's verdict after that seat has ended, and two evidence rows contradict the shape they test

Group R12-GOV-metrics, note `design.md` at the head above, base `3ed506859c`. Third review. The three points of the second verdict (`09ce7b7c2e`) are resolved.

**This is the third revise, so the note goes to a re-cut** (`design-review.md`). The re-cut is small: p1.5 and one evidence row. Everything else in p1, p2 and p3 stands as written and needs no new review work.

## The second verdict's points

1. **`owes_pr` too wide: resolved.** Re-run with the note's rule: of 1923 merged `fix/` heads it matches only `audit-r10-roster` (30 merges, a state ref already exempt); the second version's rule matches 79. Of 450 live topics it exempts 102, and no `audit-` or `prepr-` topic is left undecided.
2. **Second reader `handoff_level`: resolved.** `ledger.py` is in p3 and asks `owes_pr`; `STATE_REF` goes; `catchup` and `plan-<x>` are decided; the evidence row covers all three readers. `pr-contract.yml:120` restores `topic_grammar.py` and no line there names `ledger.py`, so the `import topic_grammar` rule is needed as stated.
3. **`RECORD: n/a` and the environment matrix: resolved.** Prototype in a clone without a remote: an empty window prints `RECORD: 0 merged pull request(s)` with no UNCHECKED line, a window with commits prints `RECORD: n/a (no github remote on origin); 2 merge(s) read from subjects, not judged`. The base prints `RECORD: 0` with UNCHECKED on both. The matrix row therefore holds unedited over both programs.

## Revise points

1. **p1.5, the refusal reaches verdicts whose writer is gone (class-open).** The note refuses an alias or an unknown word in `push_verdict`, "since a seat can post again", and says of `cloud_relay.sh` that "the check there covers it". A cloud reviewer cannot post again. Its brief tells it not to run `bus.sh` and to return on a probe ref (`tools/audit/seat/cloud_dispatch.py:377-392`), and the relay runs `push-verdict` later (`cloud_relay.sh:199`, `:348`). A refusal there fails each pass; the third marks the ref `retries-spent` and leaves an `OWED probe-refused` line for the orchestrator (`:423-435`; the relay's own self-test row "a push failing every pass is refused on the third try"). The finished review is not posted. The seat had no way to know: its brief says only that "the class is lower-case letters and dashes" (`:361-364`), and `fix-review.md:7` says `[a-z-]+`. By the note's own count 72 of 421 blocked verdicts used such a word.
   Fix wanted: add `tools/audit/seat/cloud_dispatch.py` to p1, so that the brief makes the seat run `policy_lint.mjs --verdict-class <word>` before it pushes its probe ref. State what the relay does with a word that still fails: post the verdict and print the word, never spend the retries on it. Add an evidence row in the `cloud_relay.sh` self-test: a relayed `blocked <sha> zz-word:` is posted and named.
   Carry: R12-GOV-metrics (item #4511)

2. **Section 6, p1.5 row (harness).** Its control says "every taught word, alias and `seat-refused` passes". The shape says rc 1 for an alias and "refused at posting". No code meets both. The row is left from the version before the alias rule.
   Fix wanted: the control reads "every taught word, `seat-refused` included, passes", and the failing test gains `test-gap`, refused with `mutation-vacuous` named.
   Carry: R12-GOV-metrics (item #4511)

3. **Section 6, #3656 row (harness).** Its control says a cancelled run answers `None`. Section 7 says `first_owed_red` uses "the same `classify`". In `merge_train.py` `run_state` answers `red` for `cancelled`, so with that `classify` a cancelled owed check is a red. The coordinator's ruling asks for the same predicate, so this decides what the 20-dispatch reading measures.
   Fix wanted: choose one and write it in both places. Either a cancelled run counts as red and the control goes, with those cases listed among the disagreements, or `first_owed_red` leaves cancelled runs out before `classify`, and the note names that as the one difference and says a live watcher shares it.
   Carry: R12-GOV-metrics (item #3656)

## Decisions

- **#3656**: ruled. Section 7 replays one function and lists each disagreement, which is what the ruling asks, once point 3 is settled. The early-return policy pull request stays with tvofi.
  Carry: #3656
- **#3961**: ruled. The note keeps it open with a replay as a reading and does not claim the week. Its text says the live week starts when the host's `bus.sh` is updated; the inputs ref says that was done on 25 December, 00:06Z. Correct the sentence and take that item off the open list.
  Carry: #3961
- **#3758**: ruled. The note gives the corrected row text and does not close the issue.
  Carry: #3758

## Notes for the fixer

- `spike/p1_p3.patch` holds a planted mutant: its `cloud_relay.sh` hunk (`|| true || { echo "cloud_relay: could not list merged PRs`) is `R6_merged_unread_clears` of `tools/audit/seat/r10_ledger_mutants.py`. With it a failed read of the merged list no longer stops the handoff level. The note does not name that file. Do not take the hunk; the designer should drop it from the spike.
  Carry: R12-GOV-metrics (item D14-s1-82)
- `first_owed_red` must be registered in `FINAL_READERS` (`merge_train.py:564`), or `classify` raises `BlindRead` for it.
  Carry: R12-GOV-metrics (item #3656)
- Over an empty window without a remote the prototype prints `RECORD_ENUM: api`, though no API was asked. By the note's own rule that line should name what was read.
  Carry: R12-GOV-metrics (item #4507)
- Carry 0: the inputs ref now holds 538 green instants and lists the 78 heads without one, so the "only 3 rows" branch of section 7 no longer applies.
  Carry: R12-GOV-metrics (item carry 0)

## What was checked

- **Prototype**, applied to `4c8394524d` (current main): `agreement_py.py --run` reads `divergent=0`; the self-tests of `ledger.py` (134 checks), `topic_grammar.py`, `review_strength.py` and `check-wave-script.mjs` pass.
- **Matrix**: the full `policy_lint_envmatrix.mjs` run was stopped here after 10 minutes without output, so the note's 16 of 16 is not confirmed. Its `since-ref` row was measured directly, as point 3 above says.
- **Base.** Main is two first-parent commits ahead. Of the files this note edits, only `tests/entities.py` moved.
- **Not re-run:** the section 2 finder readings, which stood on this base in the first review; the parts the note lists as not prototyped; `tests/entities.py`.
- **Sibling designs.** `design/r12-design-review-readiness-r3` also plans edits to `web-fix-wave.js`, `bus.sh` and `merge_train.py`, in other functions. `design/gov-selftest-policy` lands first, as the note says.
- **Cost.** Three pull requests still fit size L with the one added file.
- **Product.** Nothing reaches `custom_components/`; no setup matrix, card view or golden is owed.

Helper agents made part of the reads (381,365 tokens). The seat's own count is not reported by its harness.
