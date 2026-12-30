INCOMPLETE

# rca-three-hotfixes

Interim, second push. Measured so far:

- #4993: the field came in with #4992. `arch-score` named it at that head, but 2 min 38 s after the merge. Reproduced: exit 1 in 84 s at the head, exit 0 at the hotfix.
- #4999: the untyped parameter came in with #4997. `doc_claims.py` fails on it at the head and on the branch before it took in main, and passes on main alone.
- #5003: came in with #4997. Runs that separate the branch from the join with main are in progress.
- No `R13-GATE-*` group exists on the named roster ref at 6c71d037, nor in its history.
