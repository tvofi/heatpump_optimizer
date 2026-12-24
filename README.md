# Architecture score study, seat S1: cost

Question: which arm's value says where defects arise and what they cost, beyond size alone and the number of changes alone?
Code read at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN); evidence set `a8b005fd95` (complete). No other study ref was read.

## Answer

1. **No arm makes a fix or a change measurably dearer.** Six cost outcomes, 78 tests: none survives correction (smallest q 0.065).
   So an arm can earn a weight only through how many defects sit on it, not through hours per defect.
2. **One arm predicts where defects arise beyond size and changes: `coord_footprint`.** Its signal is whether a function is handed the
   coordinator at all (rate x2.2, interval 1.6 to 3.0), not how many statements it holds (slope 0.01, interval -0.06 to 0.08).
3. **Today's heaviest weight, `duplication_copies` 8.93, is not supported**: 0.03, interval -0.24 to 0.40 on the same scale.
4. **The four other costed weights sit on arms that are at 0 at the PIN.** They pay nothing for any improvement still open.
5. **The proposed table is not shown to beat today's on rounds it did not see.** Pooled gain in log-likelihood per touch over size and changes:
   proposed 0.012 (-0.003 to 0.030), today's 0.010 (0.001 to 0.022). Neither predicts round 12. By the brief's rule that alone is a reason to
   change nothing; what argues for a change is points 3 and 4, not better prediction.

## Method

- **Unit**: one Python function in one round, measured in the round's opening tree, before any of its fixes: 9,931 rows, rounds 9 to 12.
- **Outcome**: how many of the round's defect-fixing pull requests touched it. The 321 fixed rows give 97 usable observations
  (16, 56, 14, 11 by round) once rows are joined by pull request and fixes with no Python function in the opening tree fall away.
  116 of 2,070 touches fell in functions the opening tree does not have.
- **Controls**: lines, statements, branches; past changes, all and last 60 days (`churn.py`); module body; round.
- **Fit**: Poisson. `predict.py` adds one arm at a time; `weigh.py` fits all together with a prior (sd 0.2 per doubling) that holds thin arms
  near zero. Intervals are 95 % and resample whole pull requests.
- **Null on shuffled data**: arm values shuffled among functions of the same round, size fifth and change third, 500 times.
- **Circularity control**: an architecture finding quotes an arm, so its fix lands on that arm by construction. `behaviour only` drops the 28
  pull requests that close any D7 or ARCH finding, leaving 69. The weights come from this set.

## Where defects arise

Slope b: log rate ratio per doubling of (value + 1). `p` is against the shuffled data, `p*` corrects for testing 14 arms.

| arm | no control | size and changes held | behaviour only | same file only | p | p* |
|---|---|---|---|---|---|---|
| coord_footprint | 0.40 | **0.17 (0.10, 0.24)** | **0.20 (0.12, 0.28)** | **0.09 (0.03, 0.13)** | 0.002 | 0.002 |
| coordinator_multiassigned_attrs | 0.58 | 0.21 (0.07, 0.30) | 0.23 (0.10, 0.34) | 0.09 (-0.05, 0.18) | 0.002 | 0.008 |
| shared_inplace_writes | 0.74 | 0.54 (-0.00, 0.83) | 0.23 (-0.23, 0.47) | 0.38 (-0.06, 0.68) | 0.012 | 0.09 |
| shape_copies | 0.08 | 0.54 (-1.43, 1.40) | -1.03 (-2.44, -0.23) | 0.90 (0.03, 1.27) | 0.012 | 0.25 |
| dead_members | 1.67 | 0.52 (-0.15, 1.19) | 0.13 (-0.31, 0.49) | 2.07 (0.76, 3.25) | 0.016 | 0.38 |
| private_cross_module | 0.80 | 0.22 (0.10, 0.34) | 0.20 (0.04, 0.36) | 0.20 (-0.00, 0.34) | 0.038 | 0.28 |
| duplication_copies | 1.05 | 0.27 (-0.23, 0.76) | -0.09 (-0.56, 0.33) | 0.46 (0.03, 0.93) | 0.044 | 0.36 |
| hub_solve_writes | 0.70 | 0.15 (-0.07, 0.28) | 0.12 (-0.10, 0.25) | 0.12 (-0.09, 0.20) | 0.07 | 0.58 |
| coordinator_private_reach | 0.44 | 0.35 (-0.42, 0.70) | 0.47 (-0.09, 0.82) | 0.22 (-0.40, 0.56) | 0.08 | 0.84 |
| public_unused | 1.84 | 0.31 (-0.26, 0.94) | 0.10 (-0.37, 0.49) | 2.45 (0.43, 4.65) | 0.16 | 0.96 |
| params_over_10 | 0.80 | -0.40 (-1.01, 0.08) | -1.05 (-1.99, -0.53) | -0.27 (-0.85, 0.04) | 0.19 | 0.92 |
| computed_attr_access | 0.38 | 0.07 (-0.20, 0.28) | 0.19 (-0.16, 0.40) | -0.05 (-0.37, 0.17) | 0.68 | 1.0 |
| reflective_writes | 0.61 | 0.06 (-0.43, 0.36) | 0.17 (-0.48, 0.54) | -0.07 (-0.67, 0.25) | 0.76 | 1.0 |
| literal_clone_copies | 0.33 | -0.00 (-0.08, 0.06) | 0.02 (-0.08, 0.08) | 0.05 (-0.04, 0.19) | 0.99 | 1.0 |

- **Told plainly that they say no more than size does here:** `literal_clone_copies`, `reflective_writes`, `computed_attr_access`, `params_over_10`.
- **`coordinator_multiassigned_attrs` is the footprint again.** Fitted together, the footprint keeps its slope and this arm falls to about 0.
- **`dead_members` and `duplication_copies` lose most of their signal once architecture findings are removed**: the fix was the deletion.
- **The footprint is the weakest in round 12**: b 0.17, 0.23, 0.17, 0.08 by round; rounds 9 and 12 each include 0.
- **Half of the footprint's slope is "which file".** Against ordinary changes (features, requests, unlabelled) it is only just not
  separate: difference 0.09 (-0.01, 0.18). Part of it says "often worked on", not "often wrong".
- **By module** the footprint stays above 0 (0.05, 0.01 to 0.08), as do eight other arms, but one row per file cannot tell them apart.
  `layer_violations` points the other way (-0.38, -0.71 to -0.16): violating modules were fixed less often. The arm has 2 left at the PIN.
- **After an arm fell in a function**, the next round's fixes there did not fall measurably for any arm (footprint, 172 functions: log
  rate ratio -0.18, -0.52 to 0.14). This is the closest test of cause the record allows, and it does not settle it.
- **The class behind each old weight** (`form.py`): fixes of `N-shared-config` do land on `shared_inplace_writes` (5 of 8 against 11 of 89
  others; rate x9.7, interval 2.7 to 18). Fixes of P2 and P3 do not land on `duplication_copies` beyond size (17 of 37 against 23 of 60; interval includes 1).

## What defects cost

Sets: 97 fixing pull requests (hours of work and hours open, wall clock, waiting included) and 285 merges of rounds 10 to 12 (reviewed heads, red
runs, conflicted merges, lines). Held: size, number and past changes of the touched functions, module body, round, change class.
Four of 78 tests fall below p 0.05, as chance alone would give; the strongest is `literal_clone_copies` on lines changed (q 0.065).
Among the controls, the number of functions touched has the clearest positive slope on red runs, conflicts, lines and hours (no interval computed).
No measured hour of work exists in the record, so **the old 5.4 hours per instance is neither confirmed nor replaced**.

## Proposed weights (all 24 arms)

`table.py` applies a fixed rule. The estimate is the per cent of a round's defects avoided by halving the arm's stock at the PIN, if the
link were causal; 1 % is 3.39 weight units, chosen so that the largest weight keeps today's 8.93. **That scale is a convention, not a finding.**
The rule: estimate where the interval clears 0 and the null; lowered where today's weight lies above the interval; otherwise unchanged.

| arm | at PIN | today | estimate (interval) | proposed | standing |
|---|---|---|---|---|---|
| coord_footprint | 2509 | 1.00 | 8.93 (3.9, 14.8) | **8.93** | separated in the pooled fit; not in round 12 alone |
| duplication_copies | 6 | 8.93 | 0.03 (-0.24, 0.40) | **gate-only** | today's weight refuted |
| params_over_10 | 7 | 1.00 | -0.10 (-0.16, -0.01) | **gate-only** | today's weight above the interval |
| private_cross_module | 6 | 1.00 | 0.71 (0.20, 1.38) | 1.00 | undecided: does not clear the null (p 0.15) |
| literal_clone_copies | 92 | 1.00 | 0.75 (-0.90, 2.37) | 1.00 | undecided |
| coordinator_multiassigned_attrs | 99 | 1.00 | -0.17 (-1.70, 1.67) | 1.00 | undecided; overlaps the footprint |
| layer_violations | 2 | 1.00 | file level only | 1.00 | untested |
| card_clone_copies | 100 | 1.00 | none possible | 1.00 | untested: card fixes are charged to whole files |
| hub_solve_writes, shared_inplace_writes | 0, 0 | 5.44 each | no stock | **gate-only** | keep the gate, above all for `shared_inplace_writes` |
| untyped_payload_keys, family_splits | 0, 0 | 6.90, 5.47 | no stock | **gate-only** | no local reading either |
| coordinator_private_reach, import_cycle_modules, dead_members, public_unused, card_dead_definitions | 0 | 1.00 | no stock | **gate-only** | |
| shape_copies | 21 | gate-only | -0.03 (-0.06, 0.00) | gate-only | no case for a weight |
| reflective_writes, computed_attr_access | 10, 27 | gate-only | 0.00, 0.03 | gate-only | no case for a weight |
| card_rule_copies | 67 | gate-only | none possible | gate-only | untested |
| family_orphan_overrides, unread_private_globals, unused_boundary_imports | 0 | gate-only | no stock | gate-only | |

**"No stock: gate-only" is an argument, not a measurement**: any rise is already refused, so at 0 a weight could only pay for removing a fault
someone first put in. It changes no verdict on a rise.

**Form.**
- Today's formula pays 25.1 for removing the last 6 clone copies and 11.3 for removing the whole footprint. The fit puts those at 0.03 %
  and 8.3 % (4.0 to 12.8) of a round's defects.
- For the footprint, presence fits better than its log, and the log better than the count (deviance gain 81, 64, 28). At the PIN 386 of 3,797
  functions are coupled; decoupling half of them reads as 4.7 % (2.5 to 6.7) of defects.
- So a weight on the footprint should reward **taking the coordinator out of a function's hands**. Trimming statements inside a coupled
  function has no support here. A count of coupled functions says this directly, but merging two functions would lower it: S3's kind of question.

**What the table would do.** The 312 open merges sum to 42.1, 21.3, 9.3 today (rounds 10, 11, 12) and 3.1, 2.8, 0.5 as proposed; 14 change sign or
become zero on one side. The target of +22.7 cannot be carried over: it must be set anew, from moves shown to be reachable.

## Strongest objections, and what would prove this wrong

- **"A fix touched it" is not "the defect was there".** A fix that restructures touches many functions. With only fixes of at most 30 functions the footprint
  holds (0.24, 0.16 to 0.32).
- **Auditors look where they are sent.** If finders read the coordinator more, it shows more defects. The record has no measure of attention.
- **An arm at 0 may be at 0 because it was priced.** The data cannot see defects that a fall prevented; it only fails to find the effect.
- **Few functions carry most arms** (7 to 59 function-rounds for nine of them). A wide interval means unknown, not harmless.
- **Duplication is the least safe of the reductions**: inside one file it does show (0.46, 0.03 to 0.93) until architecture findings are removed.
- The change-count control counts every past commit without a label, so held-out fixes are in it as unnamed changes; no id was sought or recovered.
- **Refuted if** on the held-out rows the footprint's b is at or below 0, or `duplication_copies` clears its null among behaviour fixes.

## Running it again

From the root of a full clone, `EV` holding the evidence branch's tree: `bash scripts/run_all.sh EV` (about two minutes, four cores; add `churn`
to rebuild the change counts). Held-out rows, in the published row format at `DIR/data/defects.jsonl`:
`cd scripts; python3 evaluate.py EV ../data/churn.json OUT.json --test DIR`. The seeds are fixed; `data/pin_vector.json` is the scorer's own `vector.py` on the PIN. `data/*.txt` are the printed results.
The weights in `evaluate.py` were fitted on all open rounds, which favours the proposed table there; it still does not win.
