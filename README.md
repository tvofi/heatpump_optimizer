# Architecture score study, step 3: the judge

Code read: main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN). Read: evidence `a8b005fd`, S1 `49c2eff4`, S2 `ddfc696f`, S3 `3497e566`, verifier `3378b2c2` (final, games included).
The plain page for tvofi is `FOR-TVOFI.md`. The work order is `BUILD-ORDER.md`.

## Rulings

| | question | ruling |
|---|---|---|
| a | the weights | **Stay, all of them**, except `public_unused` (c) |
| b1 | S3's three counter corrections | **Build, in a wider form.** The clone correction held; the other two are passed by a neighbouring spelling |
| b2 | the +10 form | **Do not build** |
| c | `public_unused` folded into `dead_members` | **Yes**: weight 0, still a gate |
| d | `coord_footprint` | **Keeps weight 1 and its gate.** No tolerance of 3 either |

The owner's instruction of 24 December binds every line below: the study tested the arms against later fixes only, so "does not predict fixes" does not mean "worth nothing", and by itself it removes or lowers no arm.

## Why

### a. The weights stay

- No proposed table beats today's on the rows it never saw: S1 -0.020 (-0.048, 0.004), S2 -0.008 (-0.024, 0.011), S3 +0.0005 (-0.002, 0.003). The brief makes that the end of the matter.
- S1's table also fails the owner's instruction: five of M3's seven sound de-duplications would read NULL, on the ground that copies do not predict fixes.
- S2's linear footprint pays 45.6 for a pure respelling, twice the round's target.
- S2's wish to make `coordinator_multiassigned_attrs` gate-only is refused: the held-out rows disagree (0.218, p 0.005), and M2 is partly paid through it.
- **This says "not shown to be wrong", not "shown to be right".** The size of 8.93 for copies has no support as a number of hours.

### b1. The counters: build, but wider

I ran neighbouring spellings of each game (`scripts/respellings.py`), and wrote a wider prototype (`scripts/counters.patch`, which replaces S3's).

| the edit, nothing improved | today | S3's patch | wider patch |
|---|---|---|---|
| clone, `x: Any = e` | +10.91 | 0.00 | 0.00 |
| clone, `self.x: Any = e` as well | not run | 0.00 | 0.00 |
| footprint, wrapped as static methods | +0.29 | +0.02 | +0.02 |
| **footprint, wrapped as instance methods** | not run | **+0.29** | +0.02 |
| literal, `v or v` | +3.08 | -0.06 | -0.06 |
| literal, `v and v` | not run | -0.06 * | -0.06 |
| **literal, `v if True else v`** | not run | **+1.50** * | -0.06 |

\* Measured on my first prototype, whose literal rule is S3's, unchanged (`out/respellings_judge_first.txt`). The run on S3's own patch stopped on a fault in my script.

The three rules, stated so that they close a class and not one spelling:

1. **Clone**: an annotated assignment reads as the plain one, whatever its target, and annotations never count towards a window's size.
2. **Footprint**: every method outside the coordinator class that is handed the coordinator is counted, static or not. Constructors are left out: they are wiring.
3. **Literal**: `or`, `and` and a conditional whose parts are all the same value read as that value.

- **The planned moves keep their pay.** Measured with the wider patch: M2 P1 +0.021, M2 all parts +0.162 (was +0.164), M3 together +12.018 (unchanged), #4809 +1.715. No sign changes; the largest change is 0.002.
- The other moves were read under S3's patch only, where none changed by more than 0.0002.
- The wider rule moves the PIN's footprint from 2509 to 2566. That is a new ruler, not a rise: the gate reads both sides with one scorer.
- **#4915 has 7 more footprint statements by this rule, not 4.** It was already in need of an explained rise.
- **Calibration found a fault in my first prototype, now fixed.** It counted the coordinator's own methods twice when they are handed the coordinator, and so turned `a1_G1_extract_block`, a sound extraction, from NULL to WORSENS. By the owner's instruction that alone would have refused it.
  - All 45 corpus commits and every planted and red-team case ran under the first prototype. Two verdicts moved, both by the double count (`out/calibration_first_prototype.txt`).
  - After the fix, the footprint was read again on 188 live cases and 45 corpus commits. It changes direction in none (`out/footprint_live.txt`, `out/footprint_corpus.txt`). The clone and literal rules were not touched by the fix.
  - `tests/arch_score_head.py` passed all 18 checks on the first prototype; it was not run again after the fix. The corpus commits were not measured again for the clone and literal rules.
- **Still open after this**, and to be recorded as known-open cases: rename to public (+2.81), a pure module that climbs a layer (+1.58), the `**more` bag (+0.42), empty `if` in card copies (+0.12), the setter (+0.05), 33 footprint statements (+0.02, cause not traced), a class that stores the coordinator in its constructor, and any further way of writing the same literal, such as `(v,)[0]`. Reviewers read these as `metric-gamed`.

### b2. The +10 form: not built

- **It closes no game.** It makes the prices smaller; the counters remove them. After S3's counters all eight games together read WORSENS under either form.
- **It decides nothing**: no verdict changes in 312 merges, 45 corpus commits or 22 move readings (`out/options.txt`).
- **It halves the pay for sound work**: M3 falls from +12.02 to +5.09, and #4871 from +1.72 to +0.78.
- S3 picked the number 10 and did not fit it, and the target and all earlier scores would have to be restated.
- Its real point stands: the last copy pays 8.93 and the sixth 1.99. **Reopen it** if a merge is shown to have been chosen for that price over a better one.

### c. `public_unused`: folded

- I planted one dead public function, constant, class and method. **Each was charged by both arms**, -2.00 for one fault (`out/dead_public.txt`). The verifier found the same in the evidence (5 of 5, 1 of 1, 1 of 1).
- **Sound work is still paid**: removing a dead public name earns through `dead_members`. No verdict changes in the merges, the corpus or the moves.
- **The gate must stay.** The calibration holds one case only this arm sees: a star import that leaves 42 public names unused (`a1_B8_star_import_const`, 6 to 48). It is still refused as a gate; undoing it would read 0.
- Hence a rise is still refused. Two dead functions that call each other are seen by neither arm, before or after.
- The scored arms go from 17 to 16. A 30 % fall is then worth 22.2 points, not 22.7. See "The target".

### d. The footprint keeps its weight and gate

- Without the gate, one removed clone copy would pay for 1,963 added statements. Two of the four footprint rises in the held-out merges would have become IMPROVES.
- S3's finding that six hidden writes still show as a footprint rise is a second reason.
- **The complaint has an answer already.** A rise does not stop a pull request that explains it: `gate.py` passes one line with a reason. 33 of 39 stopped merges are such cases. A silent tolerance of 3 would let 35 statements through with nobody saying why.
- **No raise of its weight now**: 0.073 (-0.038, 0.180) on held-out rows. It is the first candidate if round 12 confirms it.

## Each arm: what it stands for, and how long the ruling holds

Benefits: **D** fewer defects, **C** cheaper or safer change, **K** less knowledge written twice. *Tested, not shown* is not *shown to be zero*.

| arm (at the PIN) | weight | stands for | what is known | holds |
|---|---|---|---|---|
| coord_footprint (2509) | 1.00, gate | D, C | D: shown on open rows, not confirmed on held-out ones. C: more merge conflicts, 1.21 (1.04, 1.43), open rows only; hours: no effect found | **read again at round end** |
| duplication_copies (6) | 8.93, gate | K, C, D | D: tested, not shown. K: what the arm counts, its worth a judgement. C: only waiting time, reviews, reds and conflicts tested, nothing shown; the cost of keeping copies in step was never measured | **read again at round end** |
| coordinator_multiassigned_attrs (99) | 1.00, gate | D, C | D: open and held-out rows disagree on whether it adds to the footprint. C: judgement | **read again at round end** |
| params_over_10 (7) | 1.00, gate | C | D: tested, not shown. C: judgement | **read again at round end** |
| private_cross_module (6) | 1.00, gate | C | D: tested, undecided. C: judgement | **read again at round end** |
| literal_clone_copies (92) | 1.00, gate | K | D: tested, not shown. K: what it counts, worth a judgement | **read again at round end** |
| shared_inplace_writes (0; S3 reads 2 with #4862) | 5.44, gate | D | D: signal on open rows with all fixes kept, on few functions | **read again at round end**, live once #4862 lands |
| layer_violations (2) | 1.00, gate | C | D: file level only, no support. C: judgement | until it can be tied to functions |
| card_clone_copies (100) | 1.00, gate | K, C | nobody measured: card fixes are charged to the whole file | until card fixes are recorded by function |
| hub_solve_writes (0) | 5.44, gate | D | too few cases | until a round opens with it above 0 |
| untyped_payload_keys (0), family_splits (0) | 6.90, 5.47, gate | D | nobody measured | same |
| dead_members (0), card_dead_definitions (0) | 1.00, gate | C (less to read and test) | D: `dead_members` tested, not shown. C: judgement | same |
| coordinator_private_reach (0), import_cycle_modules (0) | 1.00, gate | C | D: private reach tested, not shown; cycles not measured. C: judgement | same |
| public_unused (0) | **0**, gate | as `dead_members` | the same fault counted twice, a star import aside | until a sound clean-up is found that only this arm would have paid |
| shape_copies, card_rule_copies, reflective_writes, computed_attr_access, family_orphan_overrides, unread_private_globals, unused_boundary_imports | 0, gate | tripwires | no signal beyond size where it could be tested | until one is shown to pay without being gamed |

**At round end**, with round 12's fixes added and the verifier's `heldout.py` unchanged:

- **Footprint**: raise its weight only if the slope's interval clears 0 on rows no seat has fitted, and the wider counter is in. A slope at or below 0 on those rows sends its weight, not its gate, back to a judge.
- **Copies**: measure what nobody has. For each clone pair in the opening tree, count the merges that changed one side, and how often the other side was changed too, changed later, or missed. **That is the benefit the arm stands for.**
- **The other live arms**: change a weight only on held-out rows, or on a measured cost of change. A missing defect signal alone is not enough.

## The planned moves

| move | today | after this ruling | reading |
|---|---|---|---|
| M2 solve pipeline, all parts | +0.164 | +0.162 | IMPROVES. **Low pay for sound work**: 101 statements. Every price tried that mends it also pays the footprint games more; rule 2 weakens that objection, so read it again at round end |
| M3, seven parts | +12.018 | +12.018 | each part IMPROVES; the smallest, P7, +0.041 |
| M1 input boundary | 0 (the plan's figure) | 0 | NULL before and after. No arm counts it, and no table proposed would |
| M4 options schema | +0.16 (aim) | not measured | no prototype |
| M5 card split | +0.73 (aim, 100 to 60) | not measured | no prototype |

**A move that reads 0 may still be planned.** The planner states the reason, the expected effect on the score and on later work, and weighs it against the round's closing time. That a sound move reads 0 is the ruler's limit, not a verdict on the move. A rename, a respelling or code merely shifted earns nothing, whatever the score prints.

## The target

- **Round 12 keeps +22.7.** `public_unused` did not change in any of the 312 merges read, and is 0 in all those of round 12, so the fold does not change a round 12 reading.
- **From round 13 the same 30 % reads +22.2** (`log2(1/0.7)` times 43.18). This is a line for tvofi to approve.
- **For the planner, not a ruling:** round 12's published merges sum to 9.3. From the PIN, the last three copies M3 reaches are worth 7.2, and M2, M4 and M5 about 1.1 more: about 17.6 in all, most of it from one arm. That is short of 22.7, and over the 40 % limit for one arm. Held-out merges are not in the 9.3.

## Limits

- `scripts/options.py` finds 26 of 45 corpus commits classified as labelled under every option; S3 wrote 27. The difference was not traced and changes no ruling, since no option moves a verdict.
- The wider patch is a prototype. Its cases on the calibration's own pinned tree are the fix seat's work.
- `ev/HEAD.txt` names the code read.

## Run it

    python3 scripts/options.py PIN_TREE S3_TREE EVIDENCE_TREE
    python3 scripts/respellings.py PIN_TREE SCORER_TREE S3_TREE clone,footprint,literal
    python3 scripts/respellings.py PIN_TREE PIN_TREE S3_TREE dead,public
    python3 scripts/moves_check.py CLONE SCORER_TREE S3_TREE

`SCORER_TREE` is a checkout of the PIN with `scripts/counters.patch` applied. `S3_TREE` and `EVIDENCE_TREE` are the trees of those two refs.

Carry: R12-OWNER-ARCHSCORE-RECALIBRATION
