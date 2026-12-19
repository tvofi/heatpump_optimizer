# R11-FRICTION-UNTAUGHT: block words no reader closes (#3369)

This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
measured at `origin/main` `82fd691f54` on 2026-12-19. The method, windows, cycles and the
kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. Evidence is in
`dev/audit/rca/r11-friction-families/`. Instruments are frozen, so the countermeasure is a
proposal.

The family is `policy_lint.mjs`'s derived `other (untaught)` family. It is every
verdict word that `VERDICT_CLASSES` in `.claude/workflows/web-fix-wave.js` does not
teach (#3369). This record follows `R10-RCA-OTHER-UNTAUGHT.md` and
`R11-CARRY-UNTAUGHT-KEYING.md`. Both refused to teach words, on the grounds that the
cost was counting noise only. That premise does not hold: this record measures a
routing effect.

## 1. The count

In window A the family row reads `37 / 46 other (untaught) (family) (of 98;
tests-red, introduced-red, main-conflict, code-defect, test-red, merge-conflict,
mutation-survivor, test-gap file their own)`. Window B adds `3 / 5`
(`stats-A.txt`, `stats-B.txt`). Of the round's untaught entries, by spelling:

| what the block reports | entries | spellings (entries) |
|---|---|---|
| a red check | 58 | `introduced-red` 21, `tests-red` 14, `test-red` 6, `red-check` 3, `red-head` 3, `ci-red-inherited` 3, `code-red` 3, `required-red` 2, `inherited-red`, `self-test-red`, `ci-unread` |
| a conflict at a merge of `main` | 17 | `merge-conflict` 10, `main-conflict` 4, `merge-resolution` 3 |
| a defect in the fixed code | at least 14 | `code-defect` 8, `regression` 2, `bug` 2, `defect`, `fix-incomplete`, and more singletons |
| a missing test | at least 9 | `test-gap` 4, `tests-gap` 3, `tests-unpinned` 2 |

Every red spelling has a taught sibling, `ci-red`, and every conflict spelling has
`conflict`. Of the code-defect spellings, only `product-tradeoff-regression`
is taught.

## 2. Cause

**An instrument writes a word the vocabulary does not hold.**
`tools/audit/seat/review_packet.py` prefixes its refusal `introduced-red:` (lines
809-818: `introduced-red: INTRODUCED <step>: a step of the non-required
instrument-self-tests job red at ...`). The reviewer copies it into the verdict's
class position. `introduced-red` is absent from `VERDICT_CLASSES`, so:

- `parseVerdict` routes it to `other`;
- the histogram keys it raw (#3637);
- `bus.sh`'s `MECHANICAL_CLASSES` lacks it.

The same holds for every red and conflict spelling.

**The readers hold four vocabularies.**

- `VERDICT_CLASSES` (the wave and the histogram).
- `MECHANICAL_CLASSES` in `tools/audit/seat/bus.sh:723` (the three-round rule).
- `REAL_CATCH` and `REAL_EXTRA` in `tools/audit/seat/review_strength.py:120-128`.
  `REAL_EXTRA` holds `tests-red` and `red-at-head`, which `VERDICT_CLASSES` does
  not.
- The derived family.

Nothing refuses or folds an unknown word at post time. `VERDICT_RE`
(`web-fix-wave.js:307`) accepts any `[a-z][a-z0-9-]*` in the class position.

**The effect is routing, measured.** `three_rounds` in `bus.sh` dispatches past
three blocked rounds only when the latest block's class is mechanical
(`mechanical_block`). Otherwise it needs a `## Re-cut` body or `--past-three
<reason>`. Over the round, the counts are:

- 75 blocks carried an untaught mechanical spelling (a red or conflict word from
  the table), on 54 PRs.
- 27 of them were a PR's third or later blocked round and were followed by
  another dispatch. Each of those dispatches needed a re-cut or an override,
  where the taught word would have needed neither.
- The bus's `past-three` ledger (out of tree) holds 173 `--past-three` overrides
  dated within round 11, on 62 PRs. Its reasons are free text, and 150 of them
  match `red|main|merge|pin|mechanical|conflict|re-record|absorb|bot`.

## 3. Process state

**(c), an instance of the registered class `N-vocabulary-drift`** ("a record's
writer holds one vocabulary and its reader holds another, so the writer accepts a
word no read can close"). That class is `barriered`. Its barrier is
`roster_lib.py`'s one registry, which `roster_edit` refuses against. The barrier's
unit is the roster's stage and size words. Verdict class words have no registry:

- the wave's literal is read by `policy_lint.mjs` and `review_strength.py`;
- `bus.sh` keeps its own subset. Its self-test checks that the subset equals
  `fixer.md`'s paragraph and that each word is in `VERDICT_CLASSES`
  (`bus.sh:2429-2440`). It checks words the readers hold, never the words a writer
  emits;
- `review_packet.py` writes a word none of them hold.

The barrier existed. Its unit did not reach this record type (`root-cause.md`
section 2), so the countermeasure extends the unit.

## 4. How far the class reaches

- `review_strength.py`'s `REAL_EXTRA` scores `tests-red` as a real catch, but the
  histogram counts it as untaught friction. One verdict therefore gets two
  readings.
- Every check between the vocabularies compares one reader's list with another's.
  None scans what a writer emits, so `review_packet.py`'s prefix passed every one
  of them.
- `R11-FRICTION-RED-AT-REVIEW.md` section 4 and `R11-FRICTION-HEAD-MOVED.md`
  section 2 both carry untaught red spellings in their counts.

## 5. Cost test

- **Defect.** 27 dispatches each needed a re-cut or a `--past-three` decision. That
  cost was not timed. At an estimated 5 min of orchestrator or relay time each (a
  reason line, plus reading the verdict log), it is 2.3 h over the round, or
  2.5 min per release cycle. This is a lower bound: it excludes any re-cut body
  that was written, and the delay before the override.
- **Countermeasure, rungs in order:**
  - **Delete:** not possible. The three-round rule is the re-cut barrier for
    judgement classes.
  - **Self-repair (proposed).**
    - (i) Teach `introduced-red` in `VERDICT_CLASSES`, since `review_packet.py`
      already writes it. Key it in the clause map to `fix-review.md` step 11.
      Whether it is mechanical is the triage's call: it is a CI red, as `ci-red`
      is.
    - (ii) Fold at read time in `parseVerdict` and `mechanical_block`: a fixed
      alias map from the red spellings in section 1 to `ci-red`, and from the
      conflict spellings to `conflict`. It would be one literal beside
      `VERDICT_CLASSES`, read by both, with `review_strength.py` reading the same
      literal.
    - Standing cost: about 0 s, one lookup per parse.
    - Benefit: the 27 re-cut-or-override dispatches (2.5 min per cycle, lower
      bound), plus one class per verdict across the four readers.
  - **A refusal at post time** (push-verdict refusing an untaught word) is the
    last rung and is not needed if (ii) folds.
- **Verdict:** passes. The standing cost is about 0 against a positive benefit.
  The induced work is one literal, one alias table, and the three readers'
  self-test arms.

## 6. Countermeasure

- **P-R11-FRICTION-VERDICT-VOCAB**, for the round-end triage (instrument L5:
  `web-fix-wave.js`, `bus.sh`, `review_strength.py`):
  - (i) and (ii) above.
  - One extension of `N-vocabulary-drift`'s barrier unit: every writer of a class
    word, `review_packet.py`'s refusal prefixes included, writes only taught or
    aliased words. A self-test scans the prefixes it emits.
- **Demonstration owed by the builder.** `mechanical_block` on a PR whose latest
  block is `introduced-red`: rc 1 today, rc 0 under the change (#3907's 2026-11-29
  block at round 5 is one such case).
- **Null control.** A judgement word such as `class-open` still refuses at round 3
  or later.
- **Change to #3369's standing.** `R11-CARRY-UNTAUGHT-KEYING.md` section 4 kept #3369
  open as a drift signal at zero cost. With (ii) in place, the family row would
  hold only genuinely new words.

## 7. Not established

- The time each `--past-three` override or re-cut cost.
- Which of the 173 overrides followed an untaught word, as opposed to another
  mechanical cause. The ledger's reasons are free text.
