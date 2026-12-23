Fix review: blocked 7ace3c5ad8c69d2276185386c351dc2c13604786 harness: the head carries #4870's class tools, blocked at 189e8cf0, and the Dependabot contract refuses the branch

Round 1, full scope: no earlier verdict or probe ref exists for this pull request. The dependency bump itself, 1ed923f2fd9a, has no blocking finding. What blocks is what was merged onto its branch: 7ab681e1b164, a batch of #4831 and #4870, and the delivery row.

pending-ci: gate

## Block

1. The head lands #4870's blocked code. `n_objective_as_money.py` and `n_vocabulary_drift.py` are byte-identical to #4870 at 189e8cf05740ec25c6ce487e8aaa66c68448ba5a, which was reviewed `blocked` for these two files, and neither exists on main. One of the defects, reproduced here (`ev/carried.txt`): replacing `if (e.id && !frictionResolves(e.id)) {` in `checkPrBody` with `if (false) {` leaves `n_vocabulary_drift.py` at `seams=0`, rc 0, the same as the clean tree. The `n_objective_as_money.py` misses were not re-measured; the file is the same blob.
   Needed: take the batch off this branch, or merge this only after the repaired #4870, with its repaired files in the head.
   Carry: #4870

2. The Dependabot contract refuses this head. `dependencyBumpProblems`, given the pull request's real commits and paths, refuses it on two clauses: 30 of 31 commits are not Dependabot's, and paths outside the configured manifests change (`ev/contract.txt`). It does so with main's module and with #4886's. It would still refuse after #4831 and #4870 merge, because the delivery-row commit and `dev/programme/delivery/4782.md` remain. Control: the Dependabot commit alone passes.
   Needed: let Dependabot recreate the branch with only its own commit, or, as the refusal text says, have a seat re-open the bump as the hpo-author App.
   Carry: dismissed: blocking finding on this branch itself.

## The bump itself

- `requirements-ci.txt` changes 3 pins and `requirements-typing.txt` 19; none is added or removed. For every changed pin the lock's hashes are exactly the set the index publishes, none missing and none foreign (`ev/pypi.txt`).
- The numeric stack (numpy, scipy) and the recorded mypy and homeassistant-stubs pair do not move.

Not run: `tests/typing_ruler.py --mypy` on the new lock, an install of either lock, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Findings

- Note: four pins now pass a limit that the old pin met: audioop-lts 0.3.1 and hass-nabucasa 2.10.0 (homeassistant 2026.12.3 pins 0.2.2 and 2.9.1), snitun 0.48.0 (hass-nabucasa pins 0.47.0) and optype 0.20.0 (scipy-stubs 1.18.1.1 needs below 0.20). CI installs this lock with `--no-deps`, so the install does not refuse. The lock's header says its override list holds every such pin and that a new one is held back instead of added; it names none of these four as an override. Hold the four, or update the header, on the replacement branch. Carry: dismissed: for the replacement branch, named above.
- Note: optype 0.20.0 is the one of the four that can move a measured number, since scipy-stubs' annotations use it. The typing job on the new lock decides that. Carry: dismissed: the cloud test measures it.
