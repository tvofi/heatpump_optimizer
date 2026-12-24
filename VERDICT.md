Fix review: merge e463a13b970d64afb8662c3239428e1ef10172b3

bus-nonce: 8eb653d9b1ecb5cfee10a1feac7e20c0
pending-ci: gate

Another review seat's verdict, `probe/pre-4892-5aa7dd1b` (1d903ace), carried to this head. Everything below the line is that seat's text, unchanged; "this head" there means 5aa7dd1b.

The signer checked only this:

- e463a13b merges 5aa7dd1b onto the earlier head 65bbd929, and its tree is 5aa7dd1b's tree (4d4519df93d6). No file differs, so the verdict holds as it stands.
- The one block at 65bbd929, the push limits in the prompt that contradict each other, is item 1 below, resolved in the commits 65bbd929..5aa7dd1b.
- It merges with main 9e8d9ab5 without a conflict.

---

Round 2, a delta review of `65bbd929daa9a909bde0a3d0540126850a9e1f7e..5aa7dd1b23f32eafc4ce96364d096e94687d94e0` against the verdict at `93cc309be3c49f98624584509eb7b14c6bf7b8ac`. Five files under `tools/audit/seat/` moved; nothing under `custom_components/` did, so the review was not widened. The body names this head.

## The prior items

1. **prompt-contradiction (the block): resolved.** The full prompt was rendered for all five roles, plus the reviewer with a pull request, the delta reviewer and the designer after a revise. Every general limit on pushes ("push nothing else", "only to that ref", "Never write to any branch except") now names `refs/heads/cloud-telemetry`; at the prior head none did. The sentences were picked with a wider rule of my own, not the self-test's pattern. The restrictive sentences it returned without the ref limit no other push: the step-push rule, the content of a return push, the push-notification rule (ev/prompt-limits-head.txt, ev/prompt-limits-prior.txt).
   Carry: dismissed: resolved at this head
2. **session-id-published: resolved.** `session_key` always returns the hashed key. The row validator, the yield validator and the collector accept that form alone, and `publish_cloud` refuses when the raw id appears in the ref name, a path, the message or a file. A planted bare web-session id and a UUID were accepted at the prior head and are refused here (ev/privacy-probe.txt).
   Carry: dismissed: resolved at this head
3. **address-in-label: resolved.** A mail-shaped label is refused; a model name with a dated suffix still passes.
   Carry: dismissed: resolved at this head
4. **ref-retention: resolved.** `prune_refs.py` keeps `cloud-telemetry` by exact name; near-miss names are not kept by that rule.
   Carry: dismissed: resolved at this head

## Mutation proof

14 targeted mutants of my own on the changed lines, each in its own clone: all killed, and the unmutated control of `cloud_dispatch.py` is green (ev/targeted-mutants.txt). They drop the telemetry ref from each of the five limits, put the raw id back in the rows, narrow the raw-id scan by its ref name and by its blobs, return short ids unhashed, loosen the collector's path rule and the yield key rule, allow mail-shaped labels, drop the prune keep, and publish an unhashed batch key.

Failing tests first: re-run at the tests-only commit `2dc01978c8`, the failures are 2, 7, 1 and 1, as the body says. The self-test totals the body quotes for the six scripts reproduce at this head (ev/self-tests.txt).

## Notes

- Note: pruner-closure: `prune_refs.py` now imports `token_ledger.py`, and the `ref-pruner` and `round-closeout` entries of `tools/ci/selftest_closures.json` do not list that file. Until main re-measures them, a pull request changing only `token_ledger.py` does not run those two steps. Both self-tests pass at this head.
  Carry: dismissed: main's drift step and the standing absorb pull request re-measure this table
- Note: root-cause-unanswered: the body says `none` under Red checks. At the prior head `pr-contract` was red because no finished codeql unit was found at that head within its 600 s wait, and `gate` was red from cancelled or absent runs. Neither names a line of this diff.
  Carry: dismissed: a wait on missing runs, not a defect of this change

## Also checked

- `git merge-tree --write-tree` against main at `d92805c868dc` is clean.
- `structure.py`, `agreement_py.py --run`, `tmp_paths.py --check` and `ref_privacy.py --check` pass.
- The delta touches no budget, `VERSION`, manifest version, notes heading or claim file.

## Not run

- `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, the architecture score and the full gate. pending-ci: gate

RESULT prior_items=4 resolved=4 targeted_mutants=14 killed=14
