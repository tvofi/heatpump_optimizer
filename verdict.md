Design review: approve 6b699c7187356e57c82cbe4f79aa35f7a84fc463

Group R12-GOV-metrics, note `design.md` at the head above, base `3ed506859c`. This reviews the re-cut that answers the third `revise` (`227b907b6b`, on `662e1e7c`). All three of its points are resolved, and nothing else in the note changed.

## The last verdict's points

1. **p1.5, a refusal after the writer has gone: resolved.** Checked against `cloud_relay.sh`, `bus.sh` and `cloud_dispatch.py` on main. The reviewer's brief now orders the word check before the probe push. `relay` prints `VERDICT-CLASS` for a word that fails and still posts it, with no try spent and no `probe-refused` line. `HPO_VERDICT_RELAYED=1` lifts the word check in `push_verdict` and nothing else, and `post_verdict` sets it for `app_comment.sh`. That covers every path: `relay` serves both `probe/rev-*` and `probe/revt-*`. The one other direct caller of `app_comment.sh`, `merge_pr.sh:530`, posts at the merge, where the verdict is `merge` and has no class word.
2. **Section 6, the p1.5 rows: resolved.** The control now holds taught words only, `seat-refused` included. `test-gap` is refused with `mutation-vacuous` named. A new row covers the relayed case, with a push that fails every pass as its control.
3. **Section 6 and 7, #3656: resolved.** A cancelled run counts as red in both places, which is what `run_state` answers in `merge_train.py`. The control is gone, and those cases are on the list of disagreements.

The planted `cloud_relay.sh` hunk is out of `spike/p1_p3.patch`, which now touches five files and applies to main.

## Rulings

None blocks the fixer.

- **#3656**, ruled by the coordinator: "a reading of 20 past dispatches satisfies the shadow if the same predicate is replayed over their recorded real states and every disagreement is listed". Section 7 does this. The early-return policy pull request stays with tvofi, after the reading.
  Carry: #3656
- **#3961**, ruled: "carry-shadow rows exist only from 25 December 00:06Z". The note keeps the issue open, which agrees. Its text is out of date, see the notes.
  Carry: #3961
- **#3758**, ruled: "the row's text is corrected, it does not close from this group". Section 8 does this.
  Carry: #3758
- **Order**, ruled: "The group comes after R12-GOV-selftest-policy". Section 8 says so and asks for p1 to be revalidated once that group merges.
  Carry: R12-GOV-metrics (item serial position)

## Notes for the fixer

- Section 7 still says the #3961 shadow has not started, and section 8 still asks the orchestrator to update the host's `bus.sh`. `INPUTS.md` on the inputs ref says that was done on 25 December at 00:06 UTC. Use that start time and drop the open item.
  Carry: R12-GOV-metrics (item #3961)
- Carry 0: `green-at.json` on the inputs ref holds 538 rows, and `no-green.txt` lists the 78 heads without one. The note's "only 3 rows" branch no longer applies.
  Carry: R12-GOV-metrics (item carry 0)
- Register `first_owed_red` in `FINAL_READERS` (`merge_train.py:564`), or `classify` raises `BlindRead` for it.
  Carry: R12-GOV-metrics (item #3656)
- Over an empty window without a remote the prototype prints `RECORD_ENUM: api`, though no API was asked (reading of the last review, not repeated). The line should name what was read.
  Carry: R12-GOV-metrics (item #4507)
- A cloud reviewer told to replace `test-gap` with `mutation-vacuous` then falls under `survivor_list.py`, which `push-verdict` runs after that seat has ended. Let the new sentence in the brief also order `survivor_list.py check <verdict.md> <ev>` for that word.
  Carry: R12-GOV-metrics (item #4511)
- In `relay`, run the word check on a `blocked` first line only. A `merge` line has no word, and the note does not say so. Give the self-test a relayed `merge` that prints no `VERDICT-CLASS` line.
  Carry: R12-GOV-metrics (item #4511)

## What was checked

- **Main** is four first-parent commits past the base (`771c3df737`). Of the files under `tools/audit/seat`, `tools/policy`, `tools/pr`, `.claude/workflows`, `.github` and `dev/governance`, and `tests/entities.py`, only `tests/entities.py`, `field_coverage.mjs` and one policy fixture moved. The note's shape stands there.
- **Prototype applied to that main:** `agreement_py.py --run` reads `divergent=0`, and the default lint reads 299 pins and 0 errors. The self-tests pass for `ledger.py` (134 checks), `topic_grammar.py`, `review_strength.py` (148), `check-wave-script.mjs` (310), `cloud_relay.sh` (591), `bus.sh` (276) and `cloud_dispatch.py` (270). The re-cut of p1.5 is not in the prototype, so the last three show only that the spike breaks nothing there.
- **Not run:** the 16-row environment matrix, `tests/entities.py`, and the finder readings of section 2. The matrix figure stays the note's own claim, and the note already has the fixer run and quote it.
- **Sibling designs.** `design/r12-design-review-readiness-r3` edits `cloud_relay.sh` at the `classify` call and leaves `cloud_dispatch.py` alone, so no seam is claimed twice. `design/gov-selftest-policy` names p1's refusal row in `app_comment.sh` and lands first.
- **Cost.** Two more files in p1. Three pull requests still fit size L.
- **Product.** Nothing reaches `custom_components/`, so no setup matrix, card view or golden is owed.
- **Head.** The dispatch brief also writes this head as `6b699c718f2b...`. The design ref is at the head named above, and that is what was reviewed.

The seat's token count is not reported by its harness.
