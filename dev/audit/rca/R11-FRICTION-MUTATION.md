# R11-FRICTION-MUTATION: fix reviews blocked `mutation-vacuous` (#3314)

This is the round-11 round-end friction analysis (card L8), written by the root-cause seat, measured
at `origin/main` `82fd691f54` on 2026-12-19. The method, the windows (A, B, 54 release cycles at a
mean of 15.2 h) and the kill-criterion read (not met) are in `R11-FRICTION-RED-AT-REVIEW.md`
section 0. Evidence is in `dev/audit/rca/r11-friction-families/`. Instruments are frozen, so this
countermeasure is a proposal.

The family is `policy_lint.mjs`'s declared `mutation` family. Its exact key
`mutation-vacuous` (#3314) carries almost all of the family's volume. This record
follows `R11-RCA-MUTATION-VACUOUS.md` (2026-11-22), which priced and proposed rules
A and B and the LINE_REVERT operator. All three landed:

- `0e5d03b837` (2026-12-03): `prepr` 7d `unpinned_line` rules A and B.
- `b6b90431ea` (2026-12-02): `mutant_run.py` LINE_REVERT, the changed-first order
  and the vacuity probe.

This record therefore also serves as their L6 probation read.

## 1. The count

- In window A, `mutation-vacuous` is 58 PRs / 79 entries.
- The family row reads `3 / 4 mutation (family) (of 67; mutation-vacuous,
  mutation-survivor file their own)`, and `mutation-survivor` adds 7 / 7.
- Window B adds `mutation-vacuous` 3 / 3, `mutation-survivor` 1 / 1 and a family
  row of 1 / 1 (`stats-A.txt`, `stats-B.txt`).
- Over the round there are 82 `mutation-vacuous` blocks, which is 1.52 per release
  cycle. From block to next verdict the median is 457 min and the mean 946 min
  (n 78, `agg.txt`).

**Before and after the countermeasures landed (split at 2026-12-03):**

| | before | after |
|---|---|---|
| `mutation-vacuous` entries per 100 `merge` verdicts | 12.6 (46 / 365) | 12.2 (36 / 295) |
| verdict-carrying PRs blocked at least once | 12.7% (35 / 276) | 10.5% (26 / 247) |

The per-verdict rate did not move. The per-PR share fell by about a sixth.

## 2. Cause: what the 36 post-landing blocks name

These are the first lines of the 36 blocks dated 2026-12-03 or later, read one by one:

| what survives | blocks | PRs |
|---|---|---|
| a guard, flag or branch of a named `tools/` instrument survives its own self-test (`record_beat.py`, `merge_train.py`, `ci_predict.py`, `churn_guard.py`, `corpus_mirror.py`) | 8 | #4079 (2), #4103, #4111, #4127 (2), #4193 (2) |
| a product line's argument, keyword, conjunct, clamp or catalog entry, reverted or deleted by hand, survives the closure's drivers | 14 | #4013 (2), #4104 (2), #4175 (2), #4192, #4200, #4202, #4203, #4223 (2), #4271, #4349 |
| a LINE_REVERT site has no result recorded in the body (prototype `vacuous_probe` rule C) | 5 | #4106, #4159 (2), #4170, #4297 |
| mutant labels only, no file named (`M3 M8 M10`, `disposeconflict`, `B-band-all, ...`) | 9 | #4071, #4079, #4099 (2), #4130, #4169, #4177, #4261, #4317 |

Two causes remain:

- **Tools population (8 of 36, more among the label-only blocks).** `mutation-autofix` mutates `custom_components/`
  only. A `tools/` site gets no driver-backed pin, and the fixer's `MUTANT_CMD` draws
  only the first 40 mutants of added lines (`fixer.md` step 2). The reviewer's
  hand mutants on guards and flags are outside both. This is `R10-RCA-MUTATION-VACUOUS.md`'s
  population T, unchanged.
- **Operator reach (14 of 36).** This is the round-11 record's main cause, and it
  is unchanged. The generated operators do not undo the argument, keyword,
  conjunct or table edits that the reviewer's step 1 undoes. LINE_REVERT reaches a
  1:1-modified line only. Whether it drew any of these 14 was not read here,
  because the bodies' LINE_REVERT results were not joined to the blocks.
- **Rule C (5 of 36)** is the one cause that an existing, static check could have
  shown before the handoff. The round-11 record deferred it pending a `fixer.md`
  step 2 sentence. The 12-03 step 2 rewrite (`2755d90698`, "the mutation proof is
  the fix's own revert, probed") does not name it. The in-tree probe's
  `ADVISORY ... rule C` (`mutant_run.py:98`) is a different rule, the
  neighbour-kill advisory.

## 3. Process state

**(c)**, as in the round-11 record. The mutation proof is run, and every printed
survivor is disposed. The proof's unit, generated operators over the diff's added
lines, still does not reach what the reviewer undoes. Rules A and B removed their
own shapes: no post-landing block is a "deleted while present" or an
"autofix-pinned equivalent" claim. The rate per verdict did not fall, because
those shapes were a minority, as that record's section 2 table already showed.

## 4. How far the class reaches

The same unit gap, where a rule is run but its universe is not tested, is
`class-open`'s (`R11-FRICTION-CLASS-OPEN.md` section 4). `mutation-survivor`
(8 entries over the round) is the same obligation under the word for a printed
survivor left undisposed.

## 5. Cost test

The cost of each block is at least one more reviewer turn: median 51.0 min,
measured on the round's red-family dispatches. That is the basis used here, since
no mutation turn was timed. The key costs 1.52 × 51.0 = **78 min per release
cycle**.

- **Rule C in `prepr` 7d `unpinned_line`, beside rules A and B.**
  - What it does: a body that names no result for a 1:1-modified line which
    LINE_REVERT draws prints the line, at the fixer's prepr.
  - Benefit: 5 blocks in the 16.5 days since landing, against 34 cycles. That is
    0.15 per cycle × 51 min = **7.5 min per cycle**.
  - Standing cost: rules A and B measured 1.6 s a run (`R11-RCA-MUTATION-VACUOUS.md`
    section 5). Rule C reads the same body and the same `mutant_run.py --list`
    output, so the estimate is the same 1.6 s. At about 26 heads per cycle (that
    record's 45 heads per 26.6 h, scaled to 15.2 h), that is about 42 s per cycle.
  - Verdict: passes.
- **Refused: a mutation lane for `tools/`.** No driver set exists. Each instrument's
  self-test is its own harness, and building one per instrument is the
  instrument-freeze work that L5 triages by instrument. Benefit ceiling:
  8 named-instrument blocks in the 34 post-landing cycles, which is 0.24 per cycle ×
  51 = 12 min per cycle, plus whatever share of the 9 label-only blocks are `tools/`.
  No cost side was measured, so no proposal is made.
- **Refused: more operators (argument, keyword, conjunct).** This repeats the
  round-11 record's refusal. No cost side was measured. The one operator that was
  built, LINE_REVERT, left the per-verdict rate unchanged (section 1), so its
  benefit cannot be used to price the next operator.

## 6. Countermeasure

- **P-R11-FRICTION-MUTATION-RULE-C**, for the round-end triage, on the narrow rung:
  an existing static step (`prepr` 7d) reads one more body-against-head line. It
  adds no new refusal, and `unpinned_line`'s advisory status is unchanged.
- **Demonstration owed by the builder.** It must fire on #4159 at the head its
  2026-12-10 block names (`coordinator.py:4661`, `:8995`), and stay silent at the
  repaired head.
- **Null control.** Silence on the last 20 merged PRs with a mutation proof.

## 7. Not established

- Which of the 9 label-only blocks belong to the tools population or to operator
  reach.
- The mutation family's own residual rows (4 entries) were not read one by one.
