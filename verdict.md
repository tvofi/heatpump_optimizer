Fix review: merge 9b78484b89633c048a765c24643ba301b476e84f
pending-ci: gate

Delta review of one commit on 2fee01b4ce21 (merge: `probe/pre-batch-outside-2fee01b4-local`). It changes tests/features_surface.py and the harness `dev/audit/harnesses/r12_outside_why_now.py`. No file of the integration changes, so what that verdict says of the code stands.

## The two notes on tests are closed

The bit-for-bit tank check now reads through `planned_tank`, with a published walk and without, with a part-load derate and without, against the house's own walk. It also requires that the walk without humidity differs, so the row cannot pass on a value that has no effect.

The why-now section alone, unmutated and with the same seven mutants as before (`ev/whymut.py`): unmutated 7 of 7 pass, and all seven mutants now make it red. Humidity left out, and a derated plan read at both circuits' level, passed at 2fee01b4 and fail here.

## The harness

The matrix rows get one plan beside them that heats the tank, because none of theirs does. I solved that plan with the integration of e27af03c and of this head: the plan has the same bits, and its account is equal and has a hot-water run.

## Findings

None.

## Still owed before the merge

- tests/stress.py on a cloud box: the counted calls (1.025x) are the author's figure.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/features_surface.py as a whole at this head (the author reports it passes), tests/stress.py, tests/entities.py and the rest of the gate.
