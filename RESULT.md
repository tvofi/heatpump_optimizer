Fix done: f5163930b9d8a451659efbbb244d2d67c6adce75

R13-SEAM-LEARN-EVIDENCE, on handoff-wip/r13-learn-evidence-d over 03f78fe6c0. BODY.md and TITLE.txt beside this file.

## Done
- docs/configuration.md and docs/how-it-works.md say the house circuit flow sensor restarts its learner when added or removed. Checked in code: it is not in fabric_learning._METERS and only the radiator row lists it. No such sentence in strings or translations. Carry: dismissed: fixed in this head
- main at 463533c559bf merged; one conflict, features_model.py, both sections kept; the change against 03f78 equals main's own. Carry: dismissed: resolved and compared
- The merge put tests/features.py 9 lines over its frozen line count (4 entity checks failed). Netted out of the branch's own comments and blank lines; no check touched, no budget raised. Carry: dismissed: fixed in this head

## Runs at f5163930b9d8a451659efbbb244d2d67c6adce75, whole, each exit 0
entities.py 3529; features.py 6456; features_model.py 1331; doc_claims.py 493 checks; structure.py STRUCTURE RATCHET PASSED. PR-body lint 0 errors; red history not read in this box.

## Notes
- features_model.py reads 1331 where the review's trial join read 1332; here it is 1326 plus main's 5 new checks. Carry: dismissed: count is accounted for
- main has since moved to 8cc5845e0b (#5822): git merge-tree merges this head cleanly; not merged here and the five not re-run on it. Carry: R13-SEAM-LEARN-EVIDENCE
- The pins ref r13-learn-evidence-pins-agy was not on origin when this ended; the 117 pins are left. BODY.md's line numbers are moved to this head. Carry: R13-SEAM-LEARN-EVIDENCE
- prepr.sh and the scoped gate were not run at this head. Carry: R13-SEAM-LEARN-EVIDENCE
