VERDICT: PASS

# ciproxy-4883-9bfc0282: CI stand-in for #4883

head=9bfc028271c739cdf97a50d877bfb152881ce754
target=9bfc028271c739cdf97a50d877bfb152881ce754
main=1f27f2b0443118814ff55182df7b4a5757674e08
merged-tree=6c09276ee55c416421311f5789e482baf2814133
merge-commit=53c017c57ef9acb3dcc05e32b30fe64f25050544

Setup: detached checkout of the head after `git fetch --unshallow --tags origin` and `git fetch origin main refs/pull/4883/head`; `python3 tests/env_drift.py --install-merge-driver` (already installed); `git merge --no-edit origin/main` clean (rc=0).

## Commands and return codes

| command | rc |
|---|---|
| `GATE_SCOPE=auto ./tests/run.sh` | 0 |
| `python3 tests/structure.py` | 0 |
| `node tools/policy/policy_lint.mjs` | 0 |
| `node tools/policy/brief_lint.mjs` | 0 |
| `python3 tests/closure.py no-copies` | 0 |

Gate summary (from gate.log): `6 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN`. This is the scoped gate, as CI runs it with GATE_SCOPE=auto.

## Notes on the run

- The first `policy_lint` and `brief_lint` attempts used a wrong path (`tests/policy_lint.py`, `tests/brief_lint.py`) and returned rc=2 with "can't open file". They were rerun with the correct `.mjs` paths; the rc=0 rows above are the reruns.
- `brief_lint` prints errors for its fixture files by design (negative fixtures). Its tree lint reads `TOTAL: 0 error(s) across 43 file(s)`.

## FAIL lines

Only one line in gate.log matches `FAIL`:

    FAIL a3:roster  [1 registered, 84 in the committed collect() roster; ...]

It is the output of a negative control inside a script that passed. The control line immediately after it reads `ok   a3:roster fails when the registered ids are not collect()'s set`. The script's exit status is 0. Because it is not a failure of the gate, no origin/main comparison was needed for it.

## VERDICT: PASS
