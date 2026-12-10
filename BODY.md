Root-cause analysis for main's `tests / closures` red on tools/audit/seat/verify_eight.py. The seat runs beside hotfix r11-hotfix-closures-verify-eight and changes no production or test code. Analysis: dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md at rca/r11-closures-verify-eight.

- Cause: 0cd09e404c added an in-process literal read (`Path("tools/audit/seat/verify_eight.py").read_text()`) to tests/entities.py. The file is INERT, so closure.py check compares it against `closures` and never against `inert_reads`. 4c658176d0 filed it under `inert_reads` (`ci_predict --apply-inert`), which cannot clear the red. The only clearing route is INERT_EXCEPT plus the closure.
- Reproduced: at 0cd09e404c, ci_predict's inert-siblings arm (tools/pr/ci_predict.py:283) prints `INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)` and advises `--apply-inert`. At 4c658176d0 it predicts no closures red.
- Process state: (c). prepr step 6d was followed, and its arm misread a literal in-process read as a glob read. Second finding, state undetermined: #4218 merged at 11:47Z with `tests / closures` red at its head (10:13Z), closures-autofix `skip-merge-failed` (10:42Z), and `gate` failed. The fix-review verdict (08:20Z) predates the red.
- Cost: 20 red closures jobs naming verify_eight.py, on 17 PRs and 1 main push, 1147 runner-min. 18 paired autofix failures. Main red at least 8.1 h. About 910 runner-min of re-runs owed.
- Countermeasure (proposal only, under the instrument freeze): narrow inert_siblings so a script naming the file as a literal routes to the INERT_EXCEPT advice and never to --apply-inert. Measured standing cost: 13.6 ms per run. Self-repair in closures-autofix is recorded as the alternative.

## Head

f70803817fd23ecf2dd63691dfddc6f29b162c0f

## Mutation proof

n/a: an analysis document only; no code, test or pinned site changed (ci_predict at this head: no unpinned mutation site).

## Null control

n/a: no code changed. The analysis's own controls are in its sections 1 and 4: ci_predict at 0cd09e404c against 4c658176d0, and the planted glob case that the proposed narrowing must keep predicting.

## Figures

none

## Red checks

none

## Forward-carry

- Proposal for round-end triage: narrow ci_predict's inert-siblings arm, analysis section 4. Carry: dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
- Merge-side finding with undetermined state (#4218 merged with an owed red unanswered at its head), analysis section 2. Carry: dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md

## Friction

- root-cause.md: contradiction: the seat brief asks for `RCA.md`, but a root-level file is unclassified (ci_predict UNCLASSIFIED and LAYOUT refusals); defect-root-cause.md records an analysis at dev/audit/rca/<id>.md, so it lives there. Carry: dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
