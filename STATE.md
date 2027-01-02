# Live review of R13-SEAM-FEEDS: state

Head read: e560bb5d763e4faf1253950aa9862ebdb3f6e777. Base: c30f79a4c5.

## Done
- Every changed line of the package read once, with callers and readers.
- Probes: pA.py (reload, silent weather entity), pA2.py (what pump and valve are sent), pA3.py (the same through an options save). rig2.py is their shared rig.

## How to run a probe
HPO_TREE=<a checkout of the head or the base> python3 pA.py

## Next
- Prices: tomorrow, an hour, a day missing, late, other units, clock changes.
- The weather service dead for two days. The detectors after a restart. The notices' begin and end.
- The finders' harnesses at both ends, own mutants.
