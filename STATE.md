# Live review of R13-SEAM-FEEDS: state

Head read: c2e4dd36ed1af036a7c4f733990edfe2d1ebce13. Base: c30f79a4c5. Findings: FOUND.tsv. What is left: the last line of RESULT.md.

## How to run a probe
HPO_TREE=<a checkout of the head or the base> python3 pA.py (rig2.py is the shared rig)
- pA, pA2, pA3, pV: options save and restart, what pump and valve are sent. pR: a start with silent weather. pF: odd states of the weather entity.
- pW: weather dead to hour 70. pS: state beside plan. pT: two entries, and a reload in an outage. pX: clock changes.
- pP, pP2, pQ: prices. pD: the detectors, base against head.

## Next
- At the frozen head: the delta since c2e4dd36ed, then the last line of RESULT.md from the front.
