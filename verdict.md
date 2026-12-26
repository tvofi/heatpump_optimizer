Fix review: merge ed1722ab14545f1079adc553b05b9e030cfadf15
pending-ci: gate

Round 1. The record alone was reviewed: it is one file, RESULT.md, on a probe ref, with no code, no BODY.md and no pull request.
Its causes, states and refusals hold. Every simulation and script result it says this seat measured was run again and agrees.
The notes below are for the text; none blocks (paperwork is a note under fix-review.md, C5).

## What was run again

RESULT #4931: the record's own script, at v11.0.9, v11.1.0 and v11.2.0: every cell of the table agrees, result and warnings. At v11.1.1, which the record names without a measurement, both replays warn under the stop.
RESULT #4931 detector: as released, the stop warns at both replays and at the cycle fence (1, 1, 1). With --rule it gives 0, 0, 1, and the null controls stay (model fails 1, worker gone 0). It is the record author's script, not a finder's; the record says so.
RESULT #4931 callers: a separate syntax-tree walk of coordinator.py at v11.2.0 finds the same callers as the class table; none is missing.
RESULT #4931 history: 2741276bde is first in v11.0.1, 72c890a5b6 first in v11.1.0. Nightly 51696732058 ran without the change and 51873101764 with it; both Home Assistant lanes of both runs were green.
RESULT #4932: 8 of 8 lives at ab7f45c2ad, start 0, no nulls: under the minimum 0.00, 0.00, 29.62, 46.46 K·h with the option and 0.00, 0.00, 0.00, 0.58 as two tanks; median gaps 0.0, 7.1, 20.4, 21.7 K. All agree. The published four-start run reads 141.18 and 144.51 against 0.52 and 2.40, as quoted.
RESULT #4932 design: the quoted sentences stand in design.md section T.2 at tag archive/design/r10-combi-tank (a605014bff).
RESULT #4934: row 21, both days, arms alone and none: 47.33, 42.83, 61.27, 116.46, with 1.18 K·h over 10.0 hours on the colder day only. All agree. The null draws were not run again; they were read in the probe's table.
RESULT process flow: d04a1285ea has none of processGeometry, PROCESS_STROKES, pv-pipe, pv-canvas, processLabelBoxes, processTilesHtml; 7cb371d3e1 has all, and its first parent none. #4359 as the cause holds, and P9 with state (c) follows root-cause.md for a barriered class.
RESULT cost tests: the products were computed again from the stated inputs and agree. #3640 took 313 min; 29 merges touched the three model files. Merges in 30 days read 554 to 561 by window, against 556. The 3 runs a merge are the record's assumption.
RESULT classes: P2, P9 and P11 are all barriered in bugclasses.json, as the record says.

## Combination matrix and null control

Not applicable: the record changes no product code, so no row of the D12 matrix can move and there is no before and after to compare. The record itself asks for the matrix run before any repair of #4934 is chosen; that repair owes the matrix.
The architecture score, the budgets, the claim files and VERSION are untouched for the same reason.

## Findings

1. Note: root-cause-incomplete: the #4934 section does not name the product's own margin against forecast error. v11.2.0 has the option confidence_margins_enabled (off by default, const.py). It raises the comfort floor by the measured error of the plan at each lead time, capped at 0.8 K (_confidence_margins in coordinator.py; docs/how-it-works.md, "Confidence margins"). Its tests seed the error and call the function; none lives a plan on a colder day. So the literal finding, that no gate test does this, stands, and so does the provisional state (a). But whoever takes the issue must know that a mechanism exists and is off, and the matrix run should have an arm with it on and an error history filled. Its effect on row 21 was not measured here.
   Carry: R12-CLASS-CLOSE-PRODUCT
2. Note: root-cause-incomplete: two callers in the #4931 table can be settled. System identification and away recovery raise into async_run_optimization, whose handler asks worker_stopping and returns "shutdown" with no warning. No handler lies between. This was read, not run. So the warning callers are the two replays, the room history and the what-if, and the table has no unknown left.
   Carry: R12-CLASS-CLOSE-PRODUCT
3. Note: figure: #4932, "One run per merge would (135 min)". That rests on 313 min, the repair time of #3640. The record it calls the one to cite has 167 min for this defect, as a floor: 0.67 x 167 = 112 min, below 135. The refusal of a gate on every change holds with either number (209 or 112 against 406). State both or drop the sentence.
   Carry: R12-OWNER-COMBI-LAYERED
4. Note: root-cause-incomplete: "The texts knew part of it" leaves out the nearest sentence. docs/configuration.md at v11.2.0 already says that two tanks in one shell, a buffer section under a hot water section, are not a combi tank and are to be set up as two tanks. The gap is a layered store that is one vessel. The setup text of part 0 should build on that sentence.
   Carry: R12-OWNER-COMBI-LAYERED-P0
5. Note: citations: before landing, (a) R12-released-heat-defects.md is on an unmerged branch, so it lands first or together, or the reference points at nothing; (b) 4474babf6c is no longer the plan's tip (1eac363ff8 is), and its PLAN.json has no group row named R12-OWNER-PROCESS-FLOW-OVERHAUL, only triage entries that target that name; (c) "the first version of this file, 3b2136c255" is a probe commit that goes when the ref is pruned.
   Carry: dismissed: a landing step for this record's own author, nothing for a later stage
