Fix review: blocked 5fe39e239614a84f4248ac653fdefc019b2e3510 harness: red on any single extra evaluation is not sound, an input change of one part in ten billion reads RED, and the null cannot see it
pending-ci: gate

Round 1. The measuring itself is right, and the known case reproduces to the evaluation. What blocks is the verdict on the evaluations: its null holds nothing. The repair is small and needs no new constant.

## Blocking finding

1. The evaluation rule. The null replays the same tree on the same input, so on a deterministic solver it is 1.0000 always, and one evaluation more is RED. That null shows that a run repeats. It does not show how far the count moves when nothing about speed has changed. The solver's path is sensitive: another last digit gives another path and another count. Measured on install-away with v11.1.0, the same code each time, with one option of the house scaled by a hair:

   | option changed | factor | evaluations | against 67704 |
   |---|---|---|---|
   | none | 1 | 67704 | 1.0000 |
   | buffer_tank_volume | 1 + 1e-10 | 67924 | 1.0032, RED |
   | buffer_tank_volume | 1 - 1e-10 | 66276 | 0.9789 |
   | comfort_temp_day | 1 + 1e-10 | 66708 | 0.9853 |
   | comfort_temp_day | 1 - 1e-10 | 65044 | 0.9607 |
   | buffer_tank_volume | 1 + 1e-6 | 65402 | 0.9660 |
   | buffer_tank_volume | 1 - 1e-6 | 66432 | 0.9812 |
   | comfort_temp_day | 1 + 1e-6 | 64752 | 0.9564 |

   Eight runs, eight counts, from 64752 to 67924: 4.9 % apart with nothing slower. Every run had 32 solves. Take any two of these runs as OLD and NEW and one of the two orders is RED. So a release that only reorders a sum gets RED or green by chance, and a real rise of a few percent can hide behind a lucky path. The body states the rule as a limit ("any evaluation increase, even of one, is red"), but the tool's own text says "RED only beyond the command's own null", and the reader takes RED for a slower release.
   The known case stays a signal: 71386 for v11.2.0 is 5.1 % above the highest of the eight and 5.4 % above the unchanged input. The spread of v11.2.0 itself was not measured. The rule cannot tell that case from the 0.3 % one.
   Owed: a null that moves with the solver's path. The simplest is general and adds no threshold: the old tree's second replay, in each round, takes the same house with one number changed in its last digits, a different change per round. The verdict then stays as it is written, and the arm costs no more runs. Three draws find only part of the spread, so the body should say how many rounds the evaluations need, or compare NEW over the same changed inputs. Also owed: a self-test row where the evaluations rise less than the null moved and the answer is green (see finding 2), and the known case read again under the new null.
   Carry: dismissed: own group repairs it on this branch

## Notes

2. Note: self-test: ten mutants of the verdict were tried by hand, five survive. Killed: judge returning False, the time null set to 1.0 or read in one direction, either arm dropped. The two the body names are among them. Survivors: the evaluation null set to 1.0; the reference solve left out of the ratio; the time null as the smallest reading instead of the widest; the median of NEW replaced by its largest or its smallest. All given rows have equal rounds, one reference time and a null with OLD's evaluations, so nothing in the self-test needs those parts. Rows that differ between rounds kill all five.
   Carry: dismissed: own group adds the rows with finding 1
3. Note: exit status: a fixture that does not exist ends in an uncaught error with rc 1, which is the status for RED; the text promises rc 2 for "could not measure". Any uncaught error in the parent does the same. An unknown ref gives rc 2, as promised.
   Carry: dismissed: own group repairs it with finding 1
4. Note: --plant-check: it runs on synthetic-dhw-only, where each of the 48 solves takes one evaluation, and it slows the clock only. So it proves the time arm on very short solves (about 2.3 s of solve time against 460 to 540 s for install-away) and never moves the evaluation arm. The body should say so.
   Carry: dismissed: a line for this group's own body
5. Note: evaluations between releases: the count is nfev plus njev. Where a release moves runs from scipy's own gradient to the batched one, one count stands for a whole batch of evaluations, so the figure falls or rises without the work doing so. Releases on both sides of such a change cannot be compared by it; the tool's text should name that.
   Carry: dismissed: a line in this group's own tool text
6. Note: the time arm: with equal trees and three rounds, normal noise gives a false RED in about 5 of 100 runs per house (simulated, 200000 draws), so about 1 in 10 over the two houses. That is acceptable for a command run by hand and should stand in the tool's text.
   Carry: dismissed: a line in this group's own tool text
7. Note: place: the self-test runs twice, in the workflow step and in tests/features_dhw.py, a script about hot water that has nothing to do with it. One place is enough; if a test script must hold it for the closures, one about replay or tools fits better.
   Carry: dismissed: own group decides with the repair
8. Note: ownership: .github/workflows/governance.yml is a code-owned path and needs tvofi's approving review, as the body says.
   Carry: dismissed: the review is asked for in the body

## What was asked, and the answer

- Is the null the command's own? Yes for time: the old tree is run a second time in every round, in rotating order, one process at a time, each time divided by a reference solve sampled around every solve. For evaluations it is the command's own but empty, finding 1.
- A planted slowdown red and the same tree green? Yes. --plant-check, two runs here with nothing else running: planted 1.490 against a null of 1.118 and 1.514 against 1.031, RED; the same tree 0.997 against 1.026 and 0.998 against 1.008, green. rc 0 both times, 3 min 7 s each.
- Is red on any single extra evaluation sound? No, finding 1.

## What was run at this head

RESULT known case on another machine: v11.1.0 67704 evaluations in 32 solves, v11.2.0 71386 in 31. Equal to the body, to the evaluation.
RESULT repeat: four replays of v11.1.0 and three of v11.2.0 with the same effective input give the same count each. (Six of them were meant as changed inputs; the house's options override the value that was changed, so they are repeats. The table above changes the options.)
RESULT self-test: 3 passed, 0 failed; tests/features_dhw.py 82 passed.
RESULT wiring: selftest_scope.py static 145 steps, 0 problems; precheck against the merge base 1 step traced (release-speed), 0 refusals.
RESULT merge: no conflict with main bb113e71. VERSION, manifest, release notes, goldens and claim files untouched. After the runs no worktree of the tool was left behind.
RESULT not run here: the full three-round known case with its times (about 75 minutes by the body); its times are the body's own. The perturbed replays ran four at a time, so their times are not used, only their counts.
The script that drove the changed inputs is this reviewer's own; it calls the tool's own measure function on a changed copy of the fixture.

## Combination matrix

Not a product feature: nothing under custom_components changes and nothing here runs in an installation, so no setup can get better or worse and no row of the matrix is reached. The null control of the product is the empty diff there.
The tool adds no constant to the product. Its own: three rounds at least, and the planted factor 1.5.
