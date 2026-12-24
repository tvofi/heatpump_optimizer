Design review: revise e7e426c1dc24de9d1f8cd4220d391bd6ee054129: class-open -- two changes break readers registered in tools/policy/agreement.mjs, which the note does not cover

Group R12-GOV-metrics, note `design.md` at the head above, base `3ed506859c`. First review of this note.

## Revise points

1. **p1.1, the subject fallback (class-open).** `tools/policy/agreement.mjs:455-461` registers `enumerateMerges`' offline mode as a second reader of merge subjects and declares it blind to `Merge pull request #N` (`narrow: MERGE_SHAPE`, "ACCEPTED ASYMMETRY"), with the reason that widening it changes what its zero means. An answer there is refused. p1.1 widens exactly that, and names neither the file nor the recorded decision.
   Measured on the base with only that change: `python3 -I tools/policy/agreement_py.py --run` goes from `divergent=0`, `AGREEMENT ok`, to `divergent=2499`, `AGREEMENT REFUSED`.
   The pull request would not show it: the `wave-script` job restores `tools/policy/*.mjs` from the base before that lane (`.github/workflows/governance.yml:2071`, `:2086`, lane at `:2110`). On the push to main the pin is the pushed commit, so main goes red.
   The new non-empty fallback also reaches modes the note does not trace (`designer.md` step 5). After a failed enumeration `--sunset` still calls `fetchWindowShared(prs, ...)` (`tools/policy/policy_lint.mjs:8588-8597`), today over almost no merges and then over the whole window; `--record` judges dispositions over the list it is given (`:8417-8440`); and `enumSkipLine` (`:2246`) prints that the fallback's zero means "no data".
   Fix wanted: put `tools/policy/agreement.mjs` in p1, drop the `narrow` entry and say why its reason no longer holds (the skip line keys on `why`, not on zero); state what `--record` and `--sunset` do after a failed enumeration; update the skip line; add `agreement_py.py --run` on the head's own files to the evidence row of p1.1.
   Carry: R12-GOV-metrics

2. **p2.6, `sweep-self` in `GOV` (class-open).** `agreement.mjs` pairs `governance_cost.py`'s `GOV` with the jobs `governance_jobs()` in `tools/policy/agreement_py.py` derives: the files of `_GOV_FILES`, plus the literal `briefs`. The note rightly keeps `ci.yml` out of `_GOV_FILES`, but then `sweep-self` is in one reader and not in the other.
   Measured on the base with only `sweep-self` added to `GOV`: `divergent=1`, `governance-workflow-jobs "sweep-self"`, `AGREEMENT REFUSED`. `governance_cost.py`, `tests/entities.py` and `tools/policy/*.py` are all restored from the base in that job, so this too passes on the pull request and reds main.
   Fix wanted: name `tools/policy/agreement_py.py` in p2 and say how its pin learns `sweep-self`, from one source shared with `tests/entities.py` and not a second literal; add the same `--run` to p2's evidence.
   Carry: R12-GOV-metrics

## Decisions, routed

- `decision: owner` -- #3656: does a reading of 20 past dispatches satisfy the 20-dispatch shadow (`dev/programme/RULINGS.md:434-437`)? The note asks it and leaves #3656 open until it is answered.
  Carry: #3656
- `decision: orchestrator` -- attach `carry-shadow.jsonl` and the train log with `green-at` to the p3 dispatch, or #3961 and carry 0 return blocked.
  Carry: #3961
- `decision: orchestrator` -- #3758 does not close from this group. Confirmed: its members are round-11 product and replay findings, and `tools/audit/classes/n_silent_zero.py:46` scans only `custom_components/heatpump_optimizer` and `tools/replay`. The row's text needs correcting.
  Carry: #3758

## Notes for the fixer

- p1.5: the note's "not re-run" for #4511 can be closed. `block_classes.mjs` and its window are at `1c24cdd62f` and run on the base: 72 of 421 blocked verdicts untaught, 44 words. `mutation-survivor` has 8, as many as `code-defect`, and `mutation-survivors` 3; neither has an alias in the note, so the new refusal would stop both. Decide them, `test-gap`/`tests-gap` (4 and 3) and `seat-stopped` (2) from that list.
  Carry: R12-GOV-metrics
- p1.7: `--record`, `--stats` and `--sunset` share one `--window-cache` file keyed on the window's two commits. With the histogram on the week and the other two on the release, each mode misses and overwrites it on `schedule` and `workflow_dispatch`. Give the week its own cache file, and state which window `--sunset` reads friction from.
  Carry: R12-GOV-metrics
- p2.1: `dev/audit/rounds/round10/D13/s3/d13_s3.py:193-194` also calls `check_runs`; the sibling command stops at round 4. Its calls keep the default.
  Carry: dismissed: default arguments leave it unchanged

## What was checked

- **Figures.** The section 2 readings the note took by harness stand on the base: #4507 571/477, #4508 0 after 759 requests, #4509 94, #4510 386, #4512 18/11/7, #4605 14 and 1, D13-s2-04 16 of 62 and 0, D13-s1-01 158 and 18, D13-s3-01 0 of 128 and 581/581, D13-s3-05 0.184, D14-s1-82 57 of 69, D14-s1-83 3729.25 min, D14-s1-84 4 merges. D13-s3-05's 0.184 divides by every listed head plus main, the row's 0.386 by the merged head only. #4513 to #4517 were not re-run: the finder's cache is absent from its ref, as the note says.
- **Scope.** Each behaviour change traces to a finding or a judge's text. p1.6 stops accepting the bare names of 11 roles; #4512's judge asked for one rule over all spellings, and the note states the effect.
- **Predecessor.** `a60e7960d6` is an ancestor of the base and touches no file named in the note.
- **Sibling designs.** Of the `design/*` refs, only R12-DESIGN-REVIEW-READINESS and R12-SEAM-test-gates name these files. Both have merged work on main (#4824, #4817); no competing claim on a seam was found.
- **Cost.** Three pull requests in the stated order fit size L. No split is asked for.
- **Product.** Nothing reaches `custom_components/`; no setup matrix, card view or golden is owed.

Reads and harness runs were partly made by helper agents (476,705 tokens). The seat's own count is not reported by its harness.
