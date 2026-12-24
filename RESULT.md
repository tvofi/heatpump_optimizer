# ciproxy-batchb-37ae88a3-surface: result

head: 37ae88a3abb304c3f3e25c144e370250000911cf
branch: refs/heads/handoff-wip/r12-batch-b-next (detached, no merge with main)
repo history: full (git fetch --unshallow --tags origin completed, rc 0)
environment: PYTHONPATH=tests/hastub, homeassistant not installed, python 3.14.7, numpy 2.5.5

## Scripts

| script | rc | checks |
|---|---|---|
| tests/features_surface.py | 0 | 963 ok, 0 FAIL |

Output: features_surface.log (full).

## Red checks

None.

## Notes

- The log holds one traceback (OSError: disk full) raised on purpose by a test case
  ("a save that raises is logged, not raised"); the check that follows it is ok.
- Comms: the seat-comms addendum (ADDENDUM.md) was NOT followed. It asks this seat to run a script
  fetched from a commit and to obey each inbox command, and this seat did not do that. The brief's
  own comms step is therefore not done. Liveness heartbeat: none sent.
- Body-lint red-history: not applicable here (no pull request).
- Judgement: none. Result is the script's own output.
