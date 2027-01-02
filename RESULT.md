INCOMPLETE
# b-audit-universe: R13-AUDIT-UNIVERSE prepared (main 33fe6194ce)
PREP.md beside this file is the builder's text: per finding, card and carry its state at main and in flight, the fix, the failing test, the traps, the waits. The moved import of D16-s1-05 passes the existing self-test (634 arms); the new arms have not been run.

## Findings by weight
1. The ledger check is green over a closed round with no judge record. Measured: VERSION 12.0.0, `rounds [8, 10, 11]`, `0 violation(s)`. Who meets it: whoever plans round 14 from the ledger. It is D14-s3-01, still true.
2. 282 of 1022 cells of the write universe cannot be witnessed by any run: the recorder answers "not recorded" for boost-partial, disinfection and upgrade, and for unavailable on a hold (1022 measured, the 282 from the code).
3. None of the 12 findings is closed by a branch read here. write-door and hold-ledger edit the same three tools and leave all four D16 findings open (their diffs).
4. Two branches record different counts on one line of class_ratchet.json (33 at main): number-door 31, measures-honest 32, and measures-honest refuses a count below its record. The one that lands second must measure again.
5. Three classes, not two, are counted by the ratchet and `open` in the ledger (measured): N-objective-as-money, N-orphan-doc and N-instrument-locator. checks-say-red refuses an `open` class that names a detector, so status and detector move in one commit.
6. The control of p2_fact_twice.py ends in an assertion on its first plant (exit 1); three of its five anchors are found 0 times (both measured), and no gate step runs it.
7. The comma in the new "uncrossed" sentences separates levels in D16 and joins one level in D4: a universe read from the briefs counts wrong by one.
8. Setting band_model_gap to 0.2 alone reddens its reader's self-test: regret_oracle.py's arm :672 expects `undecided` from this tree (read).
9. The two rules to be linked have, by the ledger's own reasons, no class that holds an instance (read): the planner has to name the classes.
10. The group's file list lacks eleven files or folders it must touch.

## Followed and found right
At main: 73 sites, 1022 cells, 240 levels, 6 surfaces, 4 solve-state lines, 41 levels without an observable. The six ledgers hold 199, 198, 152 and 132, 67, 123 rows. The four accepted cards and both carries are unbuilt.

## Left
Run the new arms (none has been run); decide I4's detector command; choose the classes for the two rule links; merge the ledgers and read their printed result.
