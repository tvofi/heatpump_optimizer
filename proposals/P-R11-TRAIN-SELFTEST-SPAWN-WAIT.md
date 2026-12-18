# P-R11-TRAIN-SELFTEST-SPAWN-WAIT

Instrument: tools/audit/seat/train.sh --self-test, the TERM/INT tree check (train.sh:338-357).

Defect: the check waits at most 200 x 0.05 s = 10 s for the fake merge_train tree to write its 5 pids. On a loaded darwin host (2026-11-27T11:24Z, two runs) none had written by then, so tn=0 and the check refuses with "left 0 of 0 pids of its tree alive". The live train (pid 8864) is unaffected; this is the self-test's spawn wait, not the signal handling it tests.

Evidence: darwin-selftest RED at 11:24:48Z; rerun at about 11:27Z refused the same way (pid 38986, tn 0). offline_spy's red the same beat did not reproduce: its rerun passed 10/10.

Proposal: refuse on tn != 5 with a distinct message ("tree never started in N s"), and wait for the spawn on a deadline that scales with load (for example 60 s), so a slow spawn is never reported as a signal-handling failure. Null control: the same self-test with merge_train.py made to ignore TERM must still refuse.

Status: round-end instrument triage (tooling freeze). No overlay is needed, because no live loop depends on this self-test.

## 2026-11-27 addendum
offline_spy.py self-test arm "a git call naming a URL remote is counted and refused" timed out (rc 124) on the local darwin self-test under the same host load; same class (fixed self-test deadline under load). Triage together at round end.
